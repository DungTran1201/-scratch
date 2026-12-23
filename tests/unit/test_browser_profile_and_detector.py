"""Unit tests for Chrome detection, sandbox enforcement, profile isolation, and lock ownership."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from object_scraper.common.errors import BrowserError, ChromeNotFoundError
from object_scraper.domain.enums import BrowserStatus, ProfileLockState
from object_scraper.infrastructure.browser.chrome_detector import ChromeDetector
from object_scraper.infrastructure.browser.health_checker import (
    BrowserHealthChecker,
    sanitize_safe_launch_args,
)
from object_scraper.infrastructure.browser.launcher import (
    SAFE_LAUNCH_ARGS,
    BrowserLauncher,
    validate_safe_launch_args,
)
from object_scraper.infrastructure.browser.profile_manager import (
    BrowserProfileManager,
    is_path_within_dir,
    is_personal_chrome_user_data_dir,
)
from object_scraper.infrastructure.browser.session import BrowserSession


@pytest.mark.unit
@pytest.mark.security
def test_personal_chrome_user_data_dir_is_blocked() -> None:
    personal = Path(r"C:\Users\PC\AppData\Local\Google\Chrome\User Data\Default")
    assert is_personal_chrome_user_data_dir(personal) is True
    mgr = BrowserProfileManager("Bad", personal)
    with pytest.raises(BrowserError, match="personal Chrome"):
        mgr.ensure_profile_dir()


@pytest.mark.unit
@pytest.mark.security
def test_sandbox_enforced_and_no_sandbox_flag_rejected(tmp_path: Path) -> None:
    assert "--no-sandbox" not in SAFE_LAUNCH_ARGS
    assert validate_safe_launch_args(SAFE_LAUNCH_ARGS) == list(SAFE_LAUNCH_ARGS)

    with pytest.raises(BrowserError, match="sandbox-disabling"):
        validate_safe_launch_args(["--no-first-run", "--no-sandbox"])

    with pytest.raises(BrowserError, match="sandbox-disabling"):
        validate_safe_launch_args(["--disable-setuid-sandbox"])

    launcher = BrowserLauncher()
    with pytest.raises(BrowserError, match="sandbox must remain enabled"):
        launcher.launch(
            executable_path=tmp_path / "chrome.exe",
            profile_dir=tmp_path / "profile",
            chromium_sandbox=False,
        )


@pytest.mark.unit
def test_sanitize_launch_args_redacts_secrets_and_detects_no_sandbox() -> None:
    safe_clean, has_no_sb = sanitize_safe_launch_args(
        '"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" '
        "--no-first-run --proxy-server=http://user:pass@proxy.local:8080 "
        "--auth-token=supersecret123 --user-data-dir=C:\\Profile"
    )
    assert has_no_sb is False
    assert "--no-first-run" in safe_clean
    assert "--proxy-server=[REDACTED]" in safe_clean
    assert "--auth-token=[REDACTED]" in safe_clean
    assert "supersecret123" not in " ".join(safe_clean)

    _, has_no_sb_bad = sanitize_safe_launch_args("chrome.exe --no-sandbox --no-first-run")
    assert has_no_sb_bad is True


@pytest.mark.unit
def test_profile_path_ancestry_rejects_sibling_prefix(tmp_path: Path) -> None:
    parent = tmp_path / "ObjectScraper" / "BrowserProfile"
    child = parent / "Default"
    sibling = tmp_path / "ObjectScraper" / "BrowserProfile2" / "Default"
    parent.mkdir(parents=True)
    child.mkdir(parents=True)
    sibling.mkdir(parents=True)

    assert is_path_within_dir(child, parent) is True
    assert is_path_within_dir(str(child).upper(), str(parent).lower()) is True
    assert is_path_within_dir(parent, parent) is True
    assert is_path_within_dir(sibling, parent) is False


@pytest.mark.unit
def test_profile_ownership_states_available_owned_and_external_lock(tmp_path: Path) -> None:
    profile = tmp_path / "ObjectScraper" / "BrowserProfile"
    mgr = BrowserProfileManager("ObjectScraper Automation", profile)
    created = mgr.ensure_profile_dir()
    assert created.is_dir()

    info = mgr.get_info(owned_by_application=False)
    assert info.exists is True
    assert info.is_locked is False
    assert info.lock_state == ProfileLockState.AVAILABLE

    # Simulate Chrome lock artifact present on disk
    lock_file = profile / "SingletonLock"
    lock_file.write_text("1234", encoding="utf-8")

    # External perspective: locked without deleting lock file
    locked, state, reason = mgr.inspect_lock_state(owned_by_application=False)
    assert locked is True
    assert state == ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS
    assert reason is not None
    assert lock_file.exists()

    # Backward-compatible wrapper still works
    compat_locked, compat_reason = mgr.check_lock()
    assert compat_locked is True
    assert compat_reason is not None

    # App-owned perspective: NOT an external lock conflict!
    owned_info = mgr.get_info(owned_by_application=True)
    assert owned_info.is_locked is False
    assert owned_info.lock_state == ProfileLockState.OWNED_BY_APPLICATION
    assert owned_info.lock_reason is None


@pytest.mark.unit
def test_health_checker_consistency_states(tmp_path: Path) -> None:
    profile = tmp_path / "ObjectScraper" / "BrowserProfile"
    profile.mkdir(parents=True)
    fake_exe = tmp_path / "chrome.exe"
    fake_exe.write_bytes(b"stub")

    detector = ChromeDetector(explicit_path=fake_exe)
    pm = BrowserProfileManager("ObjectScraper Automation", profile)
    checker = BrowserHealthChecker(detector, pm)

    # Disconnected & available
    h_disc = checker.check(BrowserSession(), verify_via_version_page=False)
    assert h_disc.status == BrowserStatus.DISCONNECTED
    assert h_disc.profile_locked is False
    assert h_disc.lock_state == ProfileLockState.AVAILABLE

    # Active & owned (even when lock artifact exists on disk)
    (profile / "SingletonLock").write_text("9999", encoding="utf-8")
    mock_ctx = MagicMock()
    mock_ctx.pages = []
    sess = BrowserSession(
        context=mock_ctx,
        executable_path=str(fake_exe),
        browser_version="159.0.8154.113",
        profile_path=str(profile),
        verified_profile_path=str(profile / "Default"),
        sandbox_enabled=True,
        has_no_sandbox_flag=False,
        launch_args=["--no-first-run"],
    )
    h_conn = checker.check(sess, verify_via_version_page=False)
    assert h_conn.status == BrowserStatus.CONNECTED
    assert h_conn.active_context is True
    assert h_conn.profile_locked is False
    assert h_conn.lock_state == ProfileLockState.OWNED_BY_APPLICATION
    assert h_conn.sandbox_enabled is True
    assert h_conn.has_no_sandbox_flag is False

    # Active with --no-sandbox flag must fail health check as ERROR
    sess_bad = BrowserSession(
        context=mock_ctx,
        executable_path=str(fake_exe),
        browser_version="159.0.8154.113",
        profile_path=str(profile),
        verified_profile_path=str(profile / "Default"),
        sandbox_enabled=True,
        has_no_sandbox_flag=True,
    )
    h_bad = checker.check(sess_bad, verify_via_version_page=False)
    assert h_bad.status == BrowserStatus.ERROR
    assert h_bad.sandbox_enabled is False
    assert h_bad.has_no_sandbox_flag is True

    # Inactive with external lock artifact -> LOCKED
    h_lock = checker.check(BrowserSession(), verify_via_version_page=False)
    assert h_lock.status == BrowserStatus.LOCKED
    assert h_lock.profile_locked is True
    assert h_lock.lock_state == ProfileLockState.LOCKED_BY_EXTERNAL_PROCESS


@pytest.mark.unit
def test_missing_chrome_executable_raises_without_chromium_fallback(tmp_path: Path) -> None:
    fake_exe = tmp_path / "missing_chrome.exe"
    detector = ChromeDetector(explicit_path=fake_exe)
    with pytest.raises(ChromeNotFoundError):
        detector.detect_executable()
