"""Optional independent Google Sheets integration endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from object_scraper.api.dependencies import get_container
from object_scraper.api.schemas import (
    SheetsConfigRequest,
    SheetsConfigResponse,
    SheetsSyncResponse,
    SyncHistoryResponse,
)
from object_scraper.application.services import AppContainer

router = APIRouter(prefix="/integrations/google-sheets", tags=["Google Sheets"])


@router.get("/status", response_model=SheetsConfigResponse)
def get_sheets_status(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> SheetsConfigResponse:
    cfg = container.sheets_service.get_config()
    return SheetsConfigResponse(
        configured=container.sheets_service.is_configured(),
        spreadsheet_id=cfg["spreadsheet_id"],
        worksheet_name=cfg["worksheet_name"],
        credentials_path=cfg["credentials_path"],
    )


@router.put("/config", response_model=SheetsConfigResponse)
def save_sheets_config(
    payload: SheetsConfigRequest,
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> SheetsConfigResponse:
    container.sheets_service.save_config(
        spreadsheet_id=payload.spreadsheet_id,
        worksheet_name=payload.worksheet_name,
        credentials_path=payload.credentials_path,
    )
    return get_sheets_status(container)


@router.post("/test")
def test_sheets_connection(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> dict[str, bool | str]:
    ok, msg = container.sheets_service.test_connection()
    return {"ok": ok, "message": msg}


@router.post("/sync", response_model=SheetsSyncResponse)
def sync_sheets(
    force: bool = Query(default=False),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> SheetsSyncResponse:
    res = container.sheets_service.sync_now(force=force)
    return SheetsSyncResponse(
        status=res.status,
        spreadsheet_id=res.spreadsheet_id,
        worksheet_name=res.worksheet_name,
        total_candidates=res.total_candidates,
        inserted_count=res.inserted_count,
        updated_count=res.updated_count,
        skipped_count=res.skipped_count,
        failed_count=res.failed_count,
        error_message=res.error_message,
    )


@router.get("/history", response_model=list[SyncHistoryResponse])
def get_sync_history(
    limit: int = Query(default=50, ge=1, le=200),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> list[SyncHistoryResponse]:
    rows = container.sheets_service.list_history(limit=limit)
    return [
        SyncHistoryResponse(
            id=r.id,
            spreadsheet_id=r.spreadsheet_id,
            worksheet_name=r.worksheet_name,
            sync_mode=r.sync_mode,
            total_candidates=r.total_candidates,
            inserted_count=r.inserted_count,
            updated_count=r.updated_count,
            skipped_count=r.skipped_count,
            failed_count=r.failed_count,
            status=r.status,
            error_message=r.error_message,
            started_at=r.started_at,
            completed_at=r.completed_at,
        )
        for r in rows
    ]
