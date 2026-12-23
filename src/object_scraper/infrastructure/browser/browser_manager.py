"""Single-owner threaded BrowserManager preventing greenlet errors and profile collisions."""

from __future__ import annotations

import contextlib
import logging
import queue
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from object_scraper.common.errors import BrowserError, BrowserProfileLockError
from object_scraper.domain.enums import BrowserStatus, ProfileLockState
from object_scraper.domain.models import BrowserHealth, BrowserProfileInfo, PageFetchResult
from object_scraper.infrastructure.browser.chrome_detector import ChromeDetector
from object_scraper.infrastructure.browser.health_checker import BrowserHealthChecker
from object_scraper.infrastructure.browser.launcher import BrowserLauncher
from object_scraper.infrastructure.browser.profile_manager import (
    BrowserProfileManager,
    find_external_chrome_processes_for_profile,
)
from object_scraper.infrastructure.browser.session import BrowserSession

logger = logging.getLogger("object_scraper.browser")


@dataclass
class _Command:
    fn: Callable[[], Any]
    done: threading.Event
    result: Any = None
    error: BaseException | None = None


class BrowserManager:
    """Owns the single Playwright persistent Chrome session on one dedicated daemon thread."""

    def __init__(
        self,
        *,
        profile_name: str,
        profile_dir: Path,
        chrome_executable_path: Path | None = None,
        headless: bool = False,
        default_timeout_ms: int = 30000,
    ) -> None:
        self.profile_manager = BrowserProfileManager(profile_name, profile_dir)
        self.detector = ChromeDetector(chrome_executable_path)
        self.launcher = BrowserLauncher()
        self.health_checker = BrowserHealthChecker(self.detector, self.profile_manager)
        self.headless = headless
        self.default_timeout_ms = default_timeout_ms
        self._session = BrowserSession()
        self._commands: queue.Queue[_Command | None] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._thread_lock = threading.Lock()
        self._health_lock = threading.Lock()
        self._owned_active = False
        self._last_health: BrowserHealth | None = None
        self._last_error: str | None = None

    def _set_owned_active(self, value: bool) -> None:
        with self._health_lock:
            self._owned_active = value

    def is_session_owned(self) -> bool:
        """Thread-safe ownership flag (never touches Playwright objects across threads)."""
        with self._health_lock:
            return self._owned_active

    def get_profile_info(self) -> BrowserProfileInfo:
        """Return profile info accounting for whether this BrowserManager owns the session."""
        return self.profile_manager.get_info(owned_by_application=self.is_session_owned())

    def list_external_profile_processes(self) -> list[dict[str, Any]]:
        """Return read-only Chrome PIDs bound to the automation profile when not app-owned."""
        if self.is_session_owned():
            return []
        return find_external_chrome_processes_for_profile(self.profile_manager.profile_dir)

    def _cache_health(self, health: BrowserHealth) -> BrowserHealth:
        with self._health_lock:
            self._last_health = health
            self._owned_active = health.active_context
        return health

    def _offline_health(self) -> BrowserHealth:
        info = self.profile_manager.get_info(owned_by_application=False)
        exe_path: str | None = None
        version: str | None = None
        err_msg: str | None = self._last_error
        status = BrowserStatus.DISCONNECTED
        try:
            exe = self.detector.detect_executable()
            exe_path = str(exe)
            version = self.detector.detect_version(exe)
        except Exception as exc:
            status = BrowserStatus.CHROME_NOT_FOUND
            err_msg = str(exc)
        if status == BrowserStatus.DISCONNECTED:
            if info.lock_state == ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS:
                status = BrowserStatus.LOCKED
                err_msg = info.lock_reason
            elif info.lock_state == ProfileLockState.UNKNOWN:
                status = BrowserStatus.ERROR
                err_msg = info.lock_reason
        return BrowserHealth(
            status=status,
            browser_name="Google Chrome",
            executable_path=exe_path,
            browser_version=version,
            profile_name=info.profile_name,
            profile_path=info.profile_dir,
            verified_profile_path=None,
            active_context=False,
            profile_locked=info.is_locked,
            lock_state=info.lock_state,
            error_message=err_msg,
        )

    def _ensure_thread(self) -> None:
        with self._thread_lock:
            if self._thread is not None and self._thread.is_alive():
                return
            self._thread = threading.Thread(
                target=self._run_loop,
                name="object-scraper-browser-owner",
                daemon=True,
            )
            self._thread.start()

    def _run_loop(self) -> None:
        while True:
            cmd = self._commands.get()
            if cmd is None:
                self._session.close()
                self._set_owned_active(False)
                break
            try:
                cmd.result = cmd.fn()
            except BaseException as exc:
                cmd.error = exc
            finally:
                cmd.done.set()

    def _dispatch(self, fn: Callable[[], Any], *, timeout: float = 60.0) -> Any:
        self._ensure_thread()
        cmd = _Command(fn=fn, done=threading.Event())
        self._commands.put(cmd)
        if not cmd.done.wait(timeout=timeout):
            raise BrowserError(f"Browser command timed out after {timeout:.0f}s.")
        if cmd.error is not None:
            raise cmd.error
        return cmd.result

    def _launch_unlocked_session(self, *, timeout_ms: int) -> None:
        """Single gated launch path enforcing isolation, external-lock check, and sandbox."""
        self._session.close()
        self._set_owned_active(False)
        exe_path = self.detector.detect_executable()
        profile_dir = self.profile_manager.ensure_profile_dir()
        locked, lock_state, lock_reason = self.profile_manager.inspect_lock_state(
            owned_by_application=False
        )
        if locked or lock_state in {
            ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS,
            ProfileLockState.UNKNOWN,
        }:
            raise BrowserProfileLockError(
                lock_reason or f"Automation browser profile is already locked: {profile_dir}"
            )
        self._session = self.launcher.launch(
            executable_path=exe_path,
            profile_dir=profile_dir,
            headless=self.headless,
            timeout_ms=timeout_ms,
            chromium_sandbox=True,
        )
        self._set_owned_active(True)
        self._last_error = None
        logger.info(
            "Launched sandboxed Google Chrome Stable (%s) with profile '%s' at %s",
            self._session.browser_version or "unknown",
            self.profile_manager.profile_name,
            profile_dir,
        )

    def launch(self, *, verify_via_version_page: bool = True) -> BrowserHealth:
        """Ensure Chrome Stable is running with sandbox enabled and the isolated profile."""

        def _op() -> BrowserHealth:
            if not self._session.is_active:
                self._launch_unlocked_session(timeout_ms=self.default_timeout_ms)
            return self._cache_health(
                self.health_checker.check(
                    self._session, verify_via_version_page=verify_via_version_page
                )
            )

        try:
            return self._dispatch(_op, timeout=max(60.0, self.default_timeout_ms / 1000.0 + 30.0))
        except Exception as exc:
            self._set_owned_active(False)
            self._last_error = str(exc)
            logger.error("Browser launch failed: %s", exc)
            info = self.profile_manager.get_info(owned_by_application=False)
            status = (
                BrowserStatus.LOCKED
                if isinstance(exc, BrowserProfileLockError)
                else BrowserStatus.ERROR
            )
            if "not detected" in str(exc).lower() or "not found" in str(exc).lower():
                status = BrowserStatus.CHROME_NOT_FOUND
            return self._cache_health(
                BrowserHealth(
                    status=status,
                    browser_name="Google Chrome",
                    executable_path=None,
                    browser_version=None,
                    profile_name=info.profile_name,
                    profile_path=info.profile_dir,
                    verified_profile_path=None,
                    active_context=False,
                    profile_locked=info.is_locked,
                    lock_state=info.lock_state,
                    error_message=str(exc),
                    remediation_hint=(
                        "Ensure Google Chrome Stable is installed and no external Chrome window "
                        "is holding the ObjectScraper automation profile. Sandbox stays enabled."
                    ),
                )
            )

    def get_health(self, *, verify_via_version_page: bool = False) -> BrowserHealth:
        """Inspect Chrome health; non-verifying polls read cached snapshot without blocking."""
        if not verify_via_version_page:
            with self._health_lock:
                cached = self._last_health
            if cached is not None:
                return cached
            return self._offline_health()

        def _op() -> BrowserHealth:
            return self._cache_health(
                self.health_checker.check(
                    self._session, verify_via_version_page=verify_via_version_page
                )
            )

        return self._dispatch(_op, timeout=20.0)

    def navigate_and_capture(
        self,
        url: str,
        *,
        timeout_ms: int | None = None,
        wait_extra_ms: int = 800,
    ) -> PageFetchResult:
        """Navigate a new tab in the active Chrome persistent context and return rendered HTML."""
        nav_timeout = timeout_ms or self.default_timeout_ms

        def _op() -> PageFetchResult:
            if not self._session.is_active:
                self._launch_unlocked_session(timeout_ms=nav_timeout)
            page = self._session.context.new_page()
            try:
                response = page.goto(url, wait_until="domcontentloaded", timeout=nav_timeout)
                with contextlib.suppress(Exception):
                    page.wait_for_load_state("networkidle", timeout=min(5000, nav_timeout))
                if wait_extra_ms > 0:
                    page.wait_for_timeout(wait_extra_ms)
                final_url = str(page.url or url)
                http_status = int(response.status) if response is not None else None
                html = str(page.content())
                title = str(page.title()) if page.title() else None
                return PageFetchResult(
                    initial_url=url,
                    final_url=final_url,
                    http_status=http_status,
                    html=html,
                    page_title=title,
                )
            finally:
                with contextlib.suppress(Exception):
                    page.close()

        return self._dispatch(_op, timeout=max(60.0, nav_timeout / 1000.0 + 30.0))

    def close(self) -> None:
        """Close the active persistent Chrome session cleanly (keeping profile data intact)."""

        def _op() -> None:
            self._session.close()
            self._set_owned_active(False)
            logger.info("Closed ObjectScraper Chrome session.")

        if self._thread is not None and self._thread.is_alive():
            self._dispatch(_op, timeout=20.0)
        self._set_owned_active(False)
        self._cache_health(self._offline_health())

    def shutdown(self) -> None:
        """Close browser session and stop the owner command thread."""
        with self._thread_lock:
            thread = self._thread
            if thread is None or not thread.is_alive():
                self._set_owned_active(False)
                return
            self._commands.put(None)
        thread.join(timeout=15.0)
        self._set_owned_active(False)
