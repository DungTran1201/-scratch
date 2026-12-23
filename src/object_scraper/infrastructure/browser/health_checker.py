"""Verifies Chrome executable, profile directory, active context, and chrome://version path."""

from __future__ import annotations

import contextlib
from pathlib import Path
from typing import Any

from object_scraper.domain.enums import BrowserStatus
from object_scraper.domain.models import BrowserHealth
from object_scraper.infrastructure.browser.chrome_detector import ChromeDetector
from object_scraper.infrastructure.browser.profile_manager import BrowserProfileManager
from object_scraper.infrastructure.browser.session import BrowserSession


def _normalize_win_path(raw: str) -> str:
    return raw.strip().rstrip("\\/").lower()


def read_chrome_version_info(
    context: Any, *, timeout_ms: int = 8000
) -> tuple[str | None, str | None]:
    """Internally open chrome://version in a temporary tab to read (profile_path, version).

    NOTE: Only invoked internally by BrowserHealthChecker; never exposed to user URL inputs.
    """
    page = None
    try:
        page = context.new_page()
        page.goto("chrome://version", wait_until="domcontentloaded", timeout=timeout_ms)
        profile_text = page.locator("#profile_path").inner_text(timeout=3000).strip()
        version_text = page.locator("#version").inner_text(timeout=3000).strip()
        return (
            profile_text or None,
            version_text.splitlines()[0].strip() if version_text else None,
        )
    except Exception:
        return None, None
    finally:
        if page is not None:
            with contextlib.suppress(Exception):
                page.close()


class BrowserHealthChecker:
    """Produces non-sensitive BrowserHealth diagnostics for Dashboard & acceptance checks."""

    def __init__(self, detector: ChromeDetector, profile_manager: BrowserProfileManager) -> None:
        self.detector = detector
        self.profile_manager = profile_manager

    def check(
        self, session: BrowserSession, *, verify_via_version_page: bool = False
    ) -> BrowserHealth:
        info = self.profile_manager.get_info()
        exe_path: Path | None = None
        detected_version: str | None = None
        try:
            exe_path = self.detector.detect_executable()
            detected_version = session.browser_version or self.detector.detect_version(exe_path)
        except Exception as exc:
            return BrowserHealth(
                status=BrowserStatus.CHROME_NOT_FOUND,
                browser_name="Google Chrome",
                executable_path=None,
                browser_version=None,
                profile_name=info.profile_name,
                profile_path=info.profile_dir,
                verified_profile_path=None,
                active_context=False,
                error_message=str(exc),
                remediation_hint=(
                    "Install Google Chrome Stable or configure CHROME_EXECUTABLE_PATH."
                ),
            )

        active = session.is_active
        verified_path = session.verified_profile_path
        if active and verify_via_version_page:
            raw_prof, ver_from_page = read_chrome_version_info(session.context)
            if raw_prof:
                verified_path = raw_prof
                session.verified_profile_path = raw_prof
            if ver_from_page:
                detected_version = ver_from_page
                session.browser_version = ver_from_page

        if active:
            # Confirm chrome://version Profile Path actually resides under configured user_data_dir.
            if verified_path and not _normalize_win_path(verified_path).startswith(
                _normalize_win_path(info.profile_dir)
            ):
                return BrowserHealth(
                    status=BrowserStatus.ERROR,
                    browser_name="Google Chrome",
                    executable_path=str(exe_path),
                    browser_version=detected_version,
                    profile_name=info.profile_name,
                    profile_path=info.profile_dir,
                    verified_profile_path=verified_path,
                    active_context=True,
                    error_message=(
                        f"Profile mismatch detected! Expected under '{info.profile_dir}', "
                        f"but Chrome reported '{verified_path}'."
                    ),
                    remediation_hint="Close the active window and relaunch from Browser Settings.",
                )
            return BrowserHealth(
                status=BrowserStatus.CONNECTED,
                browser_name="Google Chrome",
                executable_path=str(exe_path),
                browser_version=detected_version,
                profile_name=info.profile_name,
                profile_path=info.profile_dir,
                verified_profile_path=verified_path,
                active_context=True,
            )

        if info.is_locked:
            return BrowserHealth(
                status=BrowserStatus.LOCKED,
                browser_name="Google Chrome",
                executable_path=str(exe_path),
                browser_version=detected_version,
                profile_name=info.profile_name,
                profile_path=info.profile_dir,
                verified_profile_path=None,
                active_context=False,
                error_message=info.lock_reason or "Browser profile is locked by another process.",
                remediation_hint=(
                    "Close the Chrome window using the ObjectScraper automation profile, "
                    "then retry Launch Chrome. (App will NOT kill unrelated Chrome processes.)"
                ),
            )

        return BrowserHealth(
            status=BrowserStatus.DISCONNECTED,
            browser_name="Google Chrome",
            executable_path=str(exe_path),
            browser_version=detected_version,
            profile_name=info.profile_name,
            profile_path=info.profile_dir,
            verified_profile_path=None,
            active_context=False,
        )
