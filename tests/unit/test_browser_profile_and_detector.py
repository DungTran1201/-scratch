"""Unit tests for Chrome detection, isolated profile validation, and lock checks."""

from __future__ import annotations

from pathlib import Path

import pytest

from object_scraper.common.errors import BrowserError, ChromeNotFoundError
from object_scraper.infrastructure.browser.chrome_detector import ChromeDetector
from object_scraper.infrastructure.browser.profile_manager import (
    BrowserProfileManager,
    is_personal_chrome_user_data_dir,
)


@pytest.mark.unit
@pytest.mark.security
def test_personal_chrome_user_data_dir_is_blocked() -> None:
    personal = Path(r"C:\Users\PC\AppData\Local\Google\Chrome\User Data\Default")
    assert is_personal_chrome_user_data_dir(personal) is True
    mgr = BrowserProfileManager("Bad", personal)
    with pytest.raises(BrowserError, match="personal Chrome"):
        mgr.ensure_profile_dir()


@pytest.mark.unit
def test_dedicated_profile_created_and_lock_detected(tmp_path: Path) -> None:
    profile = tmp_path / "ObjectScraper" / "BrowserProfile"
    mgr = BrowserProfileManager("ObjectScraper Automation", profile)
    created = mgr.ensure_profile_dir()
    assert created.is_dir()
    info = mgr.get_info()
    assert info.exists is True
    assert info.is_locked is False

    # Simulate Chrome SingletonLock marker (without deleting it!)
    (profile / "SingletonLock").write_text("1234", encoding="utf-8")
    locked, reason = mgr.check_lock()
    assert locked is True
    assert reason is not None


@pytest.mark.unit
def test_missing_chrome_executable_raises_without_chromium_fallback(tmp_path: Path) -> None:
    fake_exe = tmp_path / "missing_chrome.exe"
    detector = ChromeDetector(explicit_path=fake_exe)
    with pytest.raises(ChromeNotFoundError):
        detector.detect_executable()
