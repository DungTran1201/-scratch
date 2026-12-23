"""Scraping jobs creation, status inspection, cancellation, and retry endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status

from object_scraper.api.dependencies import get_container
from object_scraper.api.schemas import (
    CreateJobRequest,
    JobDetailResponse,
    JobItemResponse,
    JobLogResponse,
    JobResponse,
    RetryJobRequest,
)
from object_scraper.application.services import AppContainer
from object_scraper.common.errors import UrlValidationError
from object_scraper.domain.entities import ScrapingJobEntity

router = APIRouter(prefix="/scraping", tags=["Scraping"])


def _to_job_schema(j: ScrapingJobEntity) -> JobResponse:
    return JobResponse(
        id=j.id,
        status=j.status,
        total_items=j.total_items,
        completed_items=j.completed_items,
        failed_items=j.failed_items,
        current_url=j.current_url,
        created_at=j.created_at,
        started_at=j.started_at,
        completed_at=j.completed_at,
        error_summary=j.error_summary,
    )


@router.post("/jobs", response_model=JobDetailResponse, status_code=status.HTTP_202_ACCEPTED)
def create_job(
    payload: CreateJobRequest,
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> JobDetailResponse:
    valid_urls, errs = container.scraping_service.validate_urls("\n".join(payload.urls))
    if errs:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "One or more URLs failed validation / SSRF checks.",
                "errors": [{"url": u, "reason": r} for u, r in errs],
            },
        )
    if not valid_urls:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": "No valid HTTP/HTTPS URLs provided."},
        )
    try:
        job_id = container.scraping_service.create_and_start_job(valid_urls)
    except UrlValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    snap = container.scraping_service.get_job_snapshot(job_id)
    if snap is None:
        raise HTTPException(status_code=500, detail="Job creation failed unexpectedly.")
    return JobDetailResponse(
        job=_to_job_schema(snap.job),
        items=[
            JobItemResponse(
                id=it.id,
                job_id=it.job_id,
                initial_url=it.initial_url,
                final_url=it.final_url,
                product_key=it.product_key,
                status=it.status,
                attempts=it.attempts,
                http_status=it.http_status,
                error_type=it.error_type,
                error_message=it.error_message,
                started_at=it.started_at,
                completed_at=it.completed_at,
            )
            for it in snap.items
        ],
        logs=[
            JobLogResponse(
                id=lg.id,
                job_id=lg.job_id,
                item_id=lg.item_id,
                level=lg.level,
                component=lg.component,
                message=lg.message,
                created_at=lg.created_at,
            )
            for lg in snap.logs
        ],
    )


@router.get("/jobs", response_model=list[JobResponse])
def list_jobs(
    limit: int = Query(default=50, ge=1, le=200),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> list[JobResponse]:
    return [_to_job_schema(j) for j in container.scraping_service.list_jobs(limit=limit)]


@router.get("/jobs/{job_id}", response_model=JobDetailResponse)
def get_job(
    job_id: int,
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> JobDetailResponse:
    snap = container.scraping_service.get_job_snapshot(job_id)
    if snap is None:
        raise HTTPException(status_code=404, detail=f"Job #{job_id} not found.")
    return JobDetailResponse(
        job=_to_job_schema(snap.job),
        items=[
            JobItemResponse(
                id=it.id,
                job_id=it.job_id,
                initial_url=it.initial_url,
                final_url=it.final_url,
                product_key=it.product_key,
                status=it.status,
                attempts=it.attempts,
                http_status=it.http_status,
                error_type=it.error_type,
                error_message=it.error_message,
                started_at=it.started_at,
                completed_at=it.completed_at,
            )
            for it in snap.items
        ],
        logs=[
            JobLogResponse(
                id=lg.id,
                job_id=lg.job_id,
                item_id=lg.item_id,
                level=lg.level,
                component=lg.component,
                message=lg.message,
                created_at=lg.created_at,
            )
            for lg in snap.logs
        ],
    )


@router.post("/jobs/{job_id}/cancel", response_model=JobResponse)
def cancel_job(
    job_id: int,
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> JobResponse:
    snap = container.scraping_service.get_job_snapshot(job_id)
    if snap is None:
        raise HTTPException(status_code=404, detail=f"Job #{job_id} not found.")
    container.scraping_service.cancel_job(job_id)
    updated = container.scraping_service.get_job_snapshot(job_id)
    if updated is None:
        raise HTTPException(status_code=500, detail=f"Job #{job_id} vanished after cancellation.")
    return _to_job_schema(updated.job)


@router.post("/jobs/{job_id}/retry")
def retry_job(
    job_id: int,
    payload: RetryJobRequest | None = None,
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> dict[str, int | str]:
    snap = container.scraping_service.get_job_snapshot(job_id)
    if snap is None:
        raise HTTPException(status_code=404, detail=f"Job #{job_id} not found.")
    include_perm = payload.include_permanent if payload else False
    reset_count = container.scraping_service.retry_job(job_id, include_permanent=include_perm)
    return {
        "job_id": job_id,
        "reset_items": reset_count,
        "status": "PENDING" if reset_count else snap.job.status,
    }
