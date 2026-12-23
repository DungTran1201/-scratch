"""Launches installed Google Chrome Stable with sandboxed Playwright persistent context."""

from __future__ import annotations

import contextlib
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

from object_scraper.common.errors import BrowserError, BrowserProfileLockError
from object_scraper.infrastructure.browser.session import BrowserSession

SAFE_LAUNCH_ARGS: tuple[str, ...] = (
    "--no-first-run",
    "--no-default-browser-check",
)

_LOCK_ERROR_MARKERS = (
    "singletonlock",
    "profile is already in use",
    "user data directory is already in use",
    "another browser instance",
    "process_singleton",
)


def _extract_chrome_version(context: Any) -> str | None:
    try:
        browser = context.browser
        if browser is not None and browser.version:
            return str(browser.version)
    except Exception:  # noqa: S110
        return None
    return None


def validate_safe_launch_args(args: tuple[str, ...] | list[str]) -> list[str]:
    """Ensure no unsupported or sandbox-disabling flags are explicitly passed."""
    cleaned: list[str] = []
    for arg in args:
        token = str(arg).strip()
        if not token:
            continue
        flag_name = token.split("=", 1)[0].lower()
        if flag_name in {"--no-sandbox", "--disable-setuid-sandbox"}:
            raise BrowserError(
                f"Refusing to launch Chrome with unsupported sandbox-disabling flag: {token}"
            )
        cleaned.append(token)
    return cleaned


class BrowserLauncher:
    """Starts and stops sandboxed Playwright persistent contexts bound to Google Chrome Stable."""

    def launch(
        self,
        *,
        executable_path: Path,
        profile_dir: Path,
        headless: bool = False,
        timeout_ms: int = 30000,
        chromium_sandbox: bool = True,
        extra_args: tuple[str, ...] = SAFE_LAUNCH_ARGS,
    ) -> BrowserSession:
        """Open a sandboxed persistent Chrome context on profile_dir (never personal profiles)."""
        if not chromium_sandbox:
            raise BrowserError(
                "Chromium sandbox must remain enabled. Refusing unsandboxed Chrome launch."
            )
        launch_args = validate_safe_launch_args(extra_args)

        pw = sync_playwright().start()
        try:
            context = pw.chromium.launch_persistent_context(
                user_data_dir=str(profile_dir),
                executable_path=str(executable_path),
                headless=headless,
                chromium_sandbox=True,
                timeout=timeout_ms,
                no_viewport=True,
                args=launch_args,
            )
        except Exception as exc:
            with contextlib.suppress(Exception):
                pw.stop()
            msg = str(exc)
            lowered = msg.lower()
            if any(marker in lowered for marker in _LOCK_ERROR_MARKERS):
                raise BrowserProfileLockError(
                    f"Automation browser profile is locked by another process: {profile_dir}. "
                    "Close the Chrome window using this automation profile and try again."
                ) from exc
            if "sandbox" in lowered:
                raise BrowserError(
                    f"Google Chrome Stable failed to start with sandbox enabled: {msg}. "
                    "No automatic fallback to --no-sandbox will be performed."
                ) from exc
            raise BrowserError(f"Failed to launch Google Chrome Stable: {msg}") from exc

        return BrowserSession(
            playwright=pw,
            context=context,
            executable_path=str(executable_path),
            browser_version=_extract_chrome_version(context),
            profile_path=str(profile_dir),
            sandbox_enabled=True,
            launch_args=list(launch_args),
        )
