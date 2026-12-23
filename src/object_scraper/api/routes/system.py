"""System health, runtime info, and redacted logs endpoints."""

from __future__ import annotations

import sys

from fastapi import APIRouter, Depends, Query

from object_scraper.api.dependencies import get_container
from object_scraper.api.schemas import HealthResponse, JobLogResponse, SystemInfoResponse
from object_scraper.application.services import AppContainer
from object_scraper.common.time_utils import utc_now_iso

router = APIRouter(prefix="/system", tags=["System"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    return HealthResponse(status="ok", timestamp=utc_now_iso())


@router.get("/info", response_model=SystemInfoResponse)
def get_info(container: AppContainer = Depends(get_container)) -> SystemInfoResponse:  # noqa: B008
    s = container.settings
    return SystemInfoResponse(
        python_version=sys.version.split()[0],
        api_host=s.api_host,
        api_port=s.api_port,
        browser_profile_name=s.browser_profile_name,
        browser_profile_dir=str(s.browser_profile_dir),
        scraper_headless=s.scraper_headless,
        google_sheets_configured=container.sheets_service.is_configured(),
    )


@router.get("/logs", response_model=list[JobLogResponse])
def get_logs(
    job_id: int | None = Query(default=None),
    level: str | None = Query(default=None),
    limit: int = Query(default=150, ge=1, le=500),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> list[JobLogResponse]:
    logs = container.scraping_service.list_logs(job_id=job_id, level=level, limit=limit)
    return [
        JobLogResponse(
            id=lg.id,
            job_id=lg.job_id,
            item_id=lg.item_id,
            level=lg.level,
            component=lg.component,
            message=lg.message,
            created_at=lg.created_at,
        )
        for lg in logs
    ]
