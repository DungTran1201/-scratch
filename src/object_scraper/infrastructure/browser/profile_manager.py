"""Manages the isolated persistent automation browser profile directory and lock ownership."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from object_scraper.common.errors import BrowserError
from object_scraper.domain.enums import ProfileLockState
from object_scraper.domain.models import BrowserProfileInfo

_PERSONAL_CHROME_MARKERS = (
    ("google", "chrome", "user data"),
    (".config", "google-chrome"),
    ("application support", "google", "chrome"),
)


def _norm_abs_path(path: str | Path) -> Path:
    resolved = Path(os.path.realpath(str(Path(path).expanduser())))
    return Path(os.path.normcase(str(resolved)))


def is_path_within_dir(child_path: str | Path, parent_dir: str | Path) -> bool:
    """Return True iff child_path equals parent_dir or resides strictly beneath it."""
    try:
        child = _norm_abs_path(child_path)
        parent = _norm_abs_path(parent_dir)
    except OSError:
        return False
    return child == parent or parent in child.parents


def is_personal_chrome_user_data_dir(path: Path) -> bool:
    """Return True if path points at or inside a standard personal Chrome User Data directory."""
    normalized_parts = tuple(p.lower() for p in path.resolve().parts)
    for marker in _PERSONAL_CHROME_MARKERS:
        mlen = len(marker)
        for i in range(len(normalized_parts) - mlen + 1):
            if normalized_parts[i : i + mlen] == marker:
                return True
    return False


def find_external_chrome_processes_for_profile(profile_dir: Path) -> list[dict[str, Any]]:
    """Read-only Windows inspection for chrome.exe processes bound to profile_dir."""
    if sys.platform != "win32":
        return []
    ps_exe = shutil.which("powershell")
    if ps_exe is None:
        return []
    target_norm = os.path.normcase(os.path.realpath(str(profile_dir))).rstrip("\\/")
    ps_cmd = (
        "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | "
        "Select-Object ProcessId, CommandLine | ConvertTo-Json -Compress"
    )
    try:
        completed = subprocess.run(  # noqa: S603
            [ps_exe, "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if completed.returncode != 0 or not completed.stdout.strip():
            return []
        raw = json.loads(completed.stdout)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return []

    rows = raw if isinstance(raw, list) else [raw]
    matches: list[dict[str, Any]] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        pid = row.get("ProcessId")
        cmdline = str(row.get("CommandLine") or "")
        if not cmdline or "--type=" in cmdline:
            continue
        if "--user-data-dir=" not in cmdline.lower():
            continue
        # Extract user-data-dir value safely without returning the full raw command line.
        lower = cmdline.lower()
        idx = lower.find("--user-data-dir=")
        rest = cmdline[idx + len("--user-data-dir=") :]
        if rest.startswith('"'):
            end_q = rest.find('"', 1)
            udd = rest[1:end_q] if end_q > 1 else rest[1:]
        else:
            udd = rest.split(" ", 1)[0]
        if is_path_within_dir(udd, target_norm):
            matches.append({"pid": pid, "matched_user_data_dir": udd})
    return matches


class BrowserProfileManager:
    """Creates, validates, and checks ownership/lock state of the dedicated automation profile."""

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

    def inspect_lock_state(
        self, *, owned_by_application: bool = False
    ) -> tuple[bool, ProfileLockState, str | None]:
        """Distinguish OWNED_BY_APPLICATION vs external lock without deleting lock files.

        The returned boolean `profile_locked` is True ONLY for external conflicts or unknown
        lock inspection errors — never when ObjectScraper itself owns the active Chrome session.
        """
        if owned_by_application:
            return False, ProfileLockState.OWNED_BY_APPLICATION, None

        try:
            exists = self.profile_dir.is_dir()
        except OSError as exc:
            return True, ProfileLockState.UNKNOWN, f"Unable to access profile directory: {exc}"

        if not exists:
            return False, ProfileLockState.AVAILABLE, None

        lock_names = ("SingletonLock", "SingletonCookie", "SingletonSocket")
        for name in lock_names:
            lock_path = self.profile_dir / name
            try:
                if lock_path.exists() or lock_path.is_symlink():
                    return (
                        True,
                        ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS,
                        f"Found external Chrome lock artifact: {lock_path.name}",
                    )
            except OSError as exc:
                return True, ProfileLockState.UNKNOWN, f"Unable to inspect {name}: {exc}"

        # On Windows, Chrome actively holds `lockfile` while running on a user data dir.
        win_lock = self.profile_dir / "lockfile"
        if win_lock.exists():
            try:
                fd = os.open(str(win_lock), os.O_RDWR | os.O_EXCL)
                os.close(fd)
            except OSError:
                procs = find_external_chrome_processes_for_profile(self.profile_dir)
                pid_note = f" (PID: {', '.join(str(p['pid']) for p in procs)})" if procs else ""
                return (
                    True,
                    ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS,
                    f"Windows profile lockfile is actively held by an external Chrome process"
                    f"{pid_note}.",
                )
        return False, ProfileLockState.AVAILABLE, None

    def check_lock(self, *, owned_by_application: bool = False) -> tuple[bool, str | None]:
        """Backward-compatible wrapper returning (profile_locked, reason)."""
        locked, _state, reason = self.inspect_lock_state(owned_by_application=owned_by_application)
        return locked, reason

    def get_info(self, *, owned_by_application: bool = False) -> BrowserProfileInfo:
        """Return non-sensitive profile metadata and ownership state for Dashboard display."""
        exists = self.profile_dir.is_dir()
        locked, lock_state, reason = self.inspect_lock_state(
            owned_by_application=owned_by_application
        )
        return BrowserProfileInfo(
            profile_name=self.profile_name,
            profile_dir=str(self.profile_dir.resolve()) if exists else str(self.profile_dir),
            exists=exists,
            is_locked=locked,
            lock_state=lock_state,
            lock_reason=reason,
        )
