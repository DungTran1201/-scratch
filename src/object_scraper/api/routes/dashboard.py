"""Dashboard metrics summary and recent activities endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from object_scraper.api.dependencies import get_container
from object_scraper.api.routes.browser import health_to_schema
from object_scraper.api.schemas import DashboardSummaryResponse, JobLogResponse
from object_scraper.application.services import AppContainer

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_summary(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> DashboardSummaryResponse:
    metrics = container.scraping_service.get_dashboard_metrics()
    health = container.browser_service.get_health(verify_via_version_page=False)
    return DashboardSummaryResponse(**metrics, browser_status=health_to_schema(health))


@router.get("/activities", response_model=list[JobLogResponse])
def get_activities(
    limit: int = Query(default=20, ge=1, le=100),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> list[JobLogResponse]:
    logs = container.scraping_service.list_logs(limit=limit)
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
