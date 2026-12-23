"""Google Chrome Stable detection, isolated profile management, launch, verify, and diagnostics."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from fastapi import APIRouter, Depends

from object_scraper.api.dependencies import get_container
from object_scraper.api.schemas import (
    BrowserConfigResponse,
    BrowserStatusResponse,
    ChromeDetectResponse,
    ProfileInitResponse,
)
from object_scraper.application.services import AppContainer
from object_scraper.domain.models import BrowserHealth

router = APIRouter(prefix="/browser", tags=["Browser"])


def health_to_schema(health: BrowserHealth) -> BrowserStatusResponse:
    return BrowserStatusResponse(
        status=health.status.value,
        browser_name=health.browser_name,
        executable_path=health.executable_path,
        browser_version=health.browser_version,
        profile_name=health.profile_name,
        profile_path=health.profile_path,
        verified_profile_path=health.verified_profile_path,
        session_mode=health.session_mode,
        active_context=health.active_context,
        profile_locked=health.profile_locked,
        lock_state=health.lock_state.value,
        sandbox_enabled=health.sandbox_enabled,
        has_no_sandbox_flag=health.has_no_sandbox_flag,
        launch_args=list(health.launch_args),
        last_verified_at=health.last_verified_at,
        error_message=health.error_message,
        remediation_hint=health.remediation_hint,
    )


@router.get("/status", response_model=BrowserStatusResponse)
def get_browser_status(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> BrowserStatusResponse:
    return health_to_schema(container.browser_service.get_health(verify_via_version_page=False))


@router.get("/config", response_model=BrowserConfigResponse)
def get_browser_config(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> BrowserConfigResponse:
    return BrowserConfigResponse(**container.browser_service.get_config())


@router.post("/detect", response_model=ChromeDetectResponse)
def detect_chrome(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> ChromeDetectResponse:
    return ChromeDetectResponse(**container.browser_service.detect_chrome())


@router.post("/initialize", response_model=ProfileInitResponse)
def initialize_profile(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> ProfileInitResponse:
    return ProfileInitResponse(**container.browser_service.initialize_profile())


@router.post("/launch", response_model=BrowserStatusResponse)
def launch_browser(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> BrowserStatusResponse:
    return health_to_schema(container.browser_service.launch(verify_via_version_page=True))


@router.post("/close", response_model=BrowserStatusResponse)
def close_browser(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> BrowserStatusResponse:
    return health_to_schema(container.browser_service.close())


@router.post("/verify", response_model=BrowserStatusResponse)
def verify_profile(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> BrowserStatusResponse:
    return health_to_schema(container.browser_service.verify_profile_path())


@router.post("/diagnostics")
def browser_diagnostics(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> dict[str, Any]:
    detect = container.browser_service.detect_chrome()
    cfg = container.browser_service.get_config()
    health = container.browser_service.get_health(verify_via_version_page=False)
    external_procs = container.browser_service.list_external_profile_processes()
    sandbox_status = (
        "Enabled"
        if health.sandbox_enabled is True
        else ("Disabled" if health.sandbox_enabled is False else "Unverified")
    )
    return {
        "chrome_detection": detect,
        "profile_config": cfg,
        "external_profile_processes": external_procs,
        "sandbox_status": sandbox_status,
        "health": asdict(health)
        | {
            "status": health.status.value,
            "lock_state": health.lock_state.value,
        },
    }
