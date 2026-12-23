"""Manages the isolated persistent automation browser profile directory."""

from __future__ import annotations

import os
from pathlib import Path

from object_scraper.common.errors import BrowserError
from object_scraper.domain.models import BrowserProfileInfo

_PERSONAL_CHROME_MARKERS = (
    ("google", "chrome", "user data"),
    (".config", "google-chrome"),
    ("application support", "google", "chrome"),
)


def is_personal_chrome_user_data_dir(path: Path) -> bool:
    """Return True if path points at or inside a standard personal Chrome User Data directory."""
    normalized_parts = tuple(p.lower() for p in path.resolve().parts)
    for marker in _PERSONAL_CHROME_MARKERS:
        mlen = len(marker)
        for i in range(len(normalized_parts) - mlen + 1):
            if normalized_parts[i : i + mlen] == marker:
                return True
    return False


class BrowserProfileManager:
    """Creates, validates, and checks lock status of the dedicated automation profile."""

    def __init__(self, profile_name: str, profile_dir: Path) -> None:
        self.profile_name = profile_name.strip() or "ObjectScraper Automation"
        self.profile_dir = profile_dir.expanduser()

    def validate_isolation(self) -> None:
        """Refuse automation directly against personal Chrome User Data directories."""
        if is_personal_chrome_user_data_dir(self.profile_dir):
            raise BrowserError(
                "Refusing to automate directly on a personal Chrome User Data directory "
                f"({self.profile_dir}). Playwright persistent context cannot safely share or "
                "modify personal Chrome profiles. Use the dedicated automation profile "
                "(default: %LOCALAPPDATA%\\ObjectScraper\\BrowserProfile)."
            )

    def ensure_profile_dir(self) -> Path:
        """Validate isolation and create the persistent profile directory if missing."""
        self.validate_isolation()
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        return self.profile_dir.resolve()

    def check_lock(self) -> tuple[bool, str | None]:
        """Conservatively detect Chrome lock markers without deleting them or killing Chrome."""
        if not self.profile_dir.is_dir():
            return False, None
        lock_names = ("SingletonLock", "SingletonCookie", "SingletonSocket")
        for name in lock_names:
            lock_path = self.profile_dir / name
            if lock_path.exists() or lock_path.is_symlink():
                return True, f"Found Chrome lock artifact: {lock_path.name}"

        # On Windows, Chrome creates/locks `lockfile` while actively running on a user data dir.
        win_lock = self.profile_dir / "lockfile"
        if win_lock.exists():
            try:
                fd = os.open(str(win_lock), os.O_RDWR | os.O_EXCL)
                os.close(fd)
            except OSError:
                return True, "Windows profile lockfile is actively held by another Chrome process."
        return False, None

    def get_info(self) -> BrowserProfileInfo:
        """Return non-sensitive profile metadata for Dashboard display."""
        exists = self.profile_dir.is_dir()
        locked, reason = self.check_lock() if exists else (False, None)
        return BrowserProfileInfo(
            profile_name=self.profile_name,
            profile_dir=str(self.profile_dir.resolve()) if exists else str(self.profile_dir),
            exists=exists,
            is_locked=locked,
            lock_reason=reason,
        )
