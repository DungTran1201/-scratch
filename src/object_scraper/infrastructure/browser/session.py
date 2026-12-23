"""Holds the single active Playwright persistent Chrome session state."""

from __future__ import annotations

import contextlib
from dataclasses import dataclass
from typing import Any


@dataclass
class BrowserSession:
    """Single-owner container for the active Playwright instance and BrowserContext."""

    playwright: Any = None
    context: Any = None
    executable_path: str | None = None
    browser_version: str | None = None
    profile_path: str | None = None
    verified_profile_path: str | None = None

    @property
    def is_active(self) -> bool:
        if self.context is None:
            return False
        try:
            # Accessing .pages verifies the underlying browser connection is still alive.
            _ = self.context.pages
            return True
        except Exception:
            return False

    def close(self) -> None:
        """Safely close BrowserContext and stop Playwright without killing unrelated Chrome."""
        ctx = self.context
        pw = self.playwright
        self.context = None
        self.playwright = None
        self.verified_profile_path = None
        if ctx is not None:
            with contextlib.suppress(Exception):
                ctx.close()
        if pw is not None:
            with contextlib.suppress(Exception):
                pw.stop()
