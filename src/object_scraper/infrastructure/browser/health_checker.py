"""Verifies Chrome executable, profile ownership, sandbox state, and chrome://version info."""

from __future__ import annotations

import contextlib
import shlex
from pathlib import Path
from typing import Any

from object_scraper.common.time_utils import utc_now_iso
from object_scraper.domain.enums import BrowserStatus, ProfileLockState
from object_scraper.domain.models import BrowserHealth
from object_scraper.infrastructure.browser.chrome_detector import ChromeDetector
from object_scraper.infrastructure.browser.profile_manager import (
    BrowserProfileManager,
    is_path_within_dir,
)
from object_scraper.infrastructure.browser.session import BrowserSession

_SENSITIVE_FLAG_KEYWORDS = ("token", "secret", "pass", "key", "auth", "cookie", "proxy")


def sanitize_safe_launch_args(command_line: str | None) -> tuple[list[str], bool | None]:
    """Parse safe Chrome CLI flags from chrome://version without exposing secrets or URLs."""
    if not command_line or not command_line.strip():
        return [], None
    try:
        tokens = shlex.split(command_line, posix=False)
    except ValueError:
        tokens = command_line.split()

    safe_flags: list[str] = []
    seen: set[str] = set()
    has_no_sandbox = False
    for raw in tokens:
        tok = raw.strip().strip('"')
        if not tok.startswith("--"):
            continue
        name, sep, val = tok.partition("=")
        name_lower = name.lower()
        if name_lower in {"--no-sandbox", "--disable-setuid-sandbox"}:
            has_no_sandbox = True
        if sep and (
            any(k in name_lower for k in _SENSITIVE_FLAG_KEYWORDS) or "@" in val or "?" in val
        ):
            rendered = f"{name}=[REDACTED]"
        else:
            rendered = f"{name}={val}" if sep else name
        if rendered not in seen:
            seen.add(rendered)
            safe_flags.append(rendered)
    return safe_flags, has_no_sandbox


def read_chrome_version_info(
    context: Any, *, timeout_ms: int = 8000
) -> tuple[str | None, str | None, str | None]:
    """Open chrome://version in a temporary tab to read (profile_path, version, command_line).

    NOTE: Only invoked internally by BrowserHealthChecker; never exposed to user URL inputs.
    """
    page = None
    try:
        page = context.new_page()
        page.goto("chrome://version", wait_until="domcontentloaded", timeout=timeout_ms)
        profile_text = page.locator("#profile_path").inner_text(timeout=3000).strip()
        version_text = page.locator("#version").inner_text(timeout=3000).strip()
        cmdline_text = page.locator("#command_line").inner_text(timeout=3000).strip()
        return (
            profile_text or None,
            version_text.splitlines()[0].strip() if version_text else None,
            cmdline_text or None,
        )
    except Exception:
        return None, None, None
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
        active = session.is_active
        info = self.profile_manager.get_info(owned_by_application=active)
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
                profile_locked=info.is_locked,
                lock_state=info.lock_state,
                error_message=str(exc),
                remediation_hint=(
                    "Install Google Chrome Stable or configure CHROME_EXECUTABLE_PATH."
                ),
            )

        verified_path = session.verified_profile_path
        launch_args = list(session.launch_args)
        has_no_sandbox = session.has_no_sandbox_flag
        last_verified_at = session.last_verified_at

        if active and verify_via_version_page:
            raw_prof, ver_from_page, raw_cmdline = read_chrome_version_info(session.context)
            last_verified_at = utc_now_iso()
            session.last_verified_at = last_verified_at
            if raw_prof:
                verified_path = raw_prof
                session.verified_profile_path = raw_prof
            if ver_from_page:
                detected_version = ver_from_page
                session.browser_version = ver_from_page
            if raw_cmdline:
                parsed_args, flag_no_sandbox = sanitize_safe_launch_args(raw_cmdline)
                launch_args = parsed_args
                has_no_sandbox = flag_no_sandbox
                session.launch_args = parsed_args
                session.has_no_sandbox_flag = flag_no_sandbox

        if active:
            sandbox_ok: bool | None
            if has_no_sandbox is not None:
                sandbox_ok = not has_no_sandbox
            else:
                sandbox_ok = session.sandbox_enabled

            if verified_path and not is_path_within_dir(verified_path, info.profile_dir):
                return BrowserHealth(
                    status=BrowserStatus.ERROR,
                    browser_name="Google Chrome",
                    executable_path=str(exe_path),
                    browser_version=detected_version,
                    profile_name=info.profile_name,
                    profile_path=info.profile_dir,
                    verified_profile_path=verified_path,
                    active_context=True,
                    profile_locked=False,
                    lock_state=ProfileLockState.OWNED_BY_APPLICATION,
                    sandbox_enabled=sandbox_ok,
                    has_no_sandbox_flag=has_no_sandbox,
                    launch_args=launch_args,
                    last_verified_at=last_verified_at,
                    error_message=(
                        f"Profile mismatch detected! Expected under '{info.profile_dir}', "
                        f"but Chrome reported '{verified_path}'."
                    ),
                    remediation_hint="Close the active window and relaunch from Browser Settings.",
                )

            if has_no_sandbox is True:
                return BrowserHealth(
                    status=BrowserStatus.ERROR,
                    browser_name="Google Chrome",
                    executable_path=str(exe_path),
                    browser_version=detected_version,
                    profile_name=info.profile_name,
                    profile_path=info.profile_dir,
                    verified_profile_path=verified_path,
                    active_context=True,
                    profile_locked=False,
                    lock_state=ProfileLockState.OWNED_BY_APPLICATION,
                    sandbox_enabled=False,
                    has_no_sandbox_flag=True,
                    launch_args=launch_args,
                    last_verified_at=last_verified_at,
                    error_message=(
                        "Chrome launched with unsupported --no-sandbox flag detected in "
                        "chrome://version command line."
                    ),
                    remediation_hint=(
                        "Close Chrome and relaunch with chromium_sandbox=True. "
                        "Do not disable Chrome sandbox."
                    ),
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
                profile_locked=False,
                lock_state=ProfileLockState.OWNED_BY_APPLICATION,
                sandbox_enabled=sandbox_ok,
                has_no_sandbox_flag=has_no_sandbox,
                launch_args=launch_args,
                last_verified_at=last_verified_at,
            )

        if info.lock_state == ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS:
            return BrowserHealth(
                status=BrowserStatus.LOCKED,
                browser_name="Google Chrome",
                executable_path=str(exe_path),
                browser_version=detected_version,
                profile_name=info.profile_name,
                profile_path=info.profile_dir,
                verified_profile_path=None,
                active_context=False,
                profile_locked=True,
                lock_state=ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS,
                error_message=info.lock_reason or "Browser profile is locked by another process.",
                remediation_hint=(
                    "Close the external Chrome window using the ObjectScraper automation profile, "
                    "then retry Launch Chrome. (App will NOT delete lock files or kill Chrome.)"
                ),
            )

        if info.lock_state == ProfileLockState.UNKNOWN:
            return BrowserHealth(
                status=BrowserStatus.ERROR,
                browser_name="Google Chrome",
                executable_path=str(exe_path),
                browser_version=detected_version,
                profile_name=info.profile_name,
                profile_path=info.profile_dir,
                verified_profile_path=None,
                active_context=False,
                profile_locked=True,
                lock_state=ProfileLockState.UNKNOWN,
                error_message=info.lock_reason or "Unable to inspect profile lock state.",
                remediation_hint="Check permissions on the ObjectScraper BrowserProfile folder.",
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
            profile_locked=False,
            lock_state=ProfileLockState.AVAILABLE,
        )
