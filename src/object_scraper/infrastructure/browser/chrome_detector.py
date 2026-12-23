"""Detects installed Google Chrome Stable executable and version (no Chromium fallback)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from object_scraper.common.errors import ChromeNotFoundError


def _read_windows_registry_chrome() -> Path | None:
    if sys.platform != "win32":
        return None
    import winreg

    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(
                hive,
                r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe",
            ) as key:
                value, _ = winreg.QueryValueEx(key, "")
                if value:
                    candidate = Path(str(value).strip('"'))
                    if candidate.is_file():
                        return candidate
        except OSError:
            continue
    return None


def _windows_candidate_paths() -> list[Path]:
    local_app_data = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]
    if local_app_data:
        candidates.append(Path(local_app_data) / "Google" / "Chrome" / "Application" / "chrome.exe")
    return candidates


def _posix_candidate_paths() -> list[Path]:
    return [
        Path("/usr/bin/google-chrome-stable"),
        Path("/usr/bin/google-chrome"),
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    ]


class ChromeDetector:
    """Finds installed Google Chrome Stable without falling back to bundled Chromium."""

    def __init__(self, explicit_path: Path | None = None) -> None:
        self.explicit_path = explicit_path

    def detect_executable(self) -> Path:
        """Return the path to installed Google Chrome Stable, or raise ChromeNotFoundError."""
        if self.explicit_path is not None:
            if self.explicit_path.is_file():
                return self.explicit_path.resolve()
            raise ChromeNotFoundError(
                f"Configured Chrome executable not found: {self.explicit_path}"
            )

        if sys.platform == "win32":
            reg_hit = _read_windows_registry_chrome()
            if reg_hit is not None:
                return reg_hit.resolve()
            for candidate in _windows_candidate_paths():
                if candidate.is_file():
                    return candidate.resolve()
        else:
            for candidate in _posix_candidate_paths():
                if candidate.is_file():
                    return candidate.resolve()

        raise ChromeNotFoundError(
            "Google Chrome Stable was not detected on this system. "
            "Install Google Chrome Stable or set CHROME_EXECUTABLE_PATH in .env. "
            "(Refusing silent fallback to bundled Chromium.)"
        )

    def detect_version(self, executable_path: Path) -> str | None:
        """Read Chrome product version via Windows FileVersionInfo or --version."""
        if not executable_path.is_file():
            return None
        if sys.platform == "win32":
            ps_exe = shutil.which("powershell")
            if ps_exe is None:
                return None
            try:
                escaped = str(executable_path).replace("'", "''")
                ps_cmd = f"(Get-Item -LiteralPath '{escaped}').VersionInfo.ProductVersion"
                completed = subprocess.run(  # noqa: S603
                    [ps_exe, "-NoProfile", "-Command", ps_cmd],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False,
                )
                version = completed.stdout.strip()
                if completed.returncode == 0 and version:
                    return version
            except (OSError, subprocess.SubprocessError):
                return None
        else:
            try:
                completed = subprocess.run(  # noqa: S603
                    [str(executable_path), "--version"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False,
                )
                version = completed.stdout.strip()
                if completed.returncode == 0 and version:
                    return version
            except (OSError, subprocess.SubprocessError):
                return None
        return None
