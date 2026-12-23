"""Safe CSV and XLSX streaming download endpoints (Vietnamese UTF-8 + formula guard)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from object_scraper.api.dependencies import get_container
from object_scraper.application.services import AppContainer

router = APIRouter(prefix="/exports", tags=["Exports"])


def _parse_ids(raw: str | None) -> list[int] | None:
    if not raw or not raw.strip():
        return None
    ids: list[int] = []
    for part in raw.split(","):
        cleaned = part.strip()
        if cleaned.isdigit():
            ids.append(int(cleaned))
    return ids or None


@router.get("/products/csv")
def export_products_csv(
    ids: str | None = Query(default=None),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> Response:
    data = container.export_service.export_products_csv(_parse_ids(ids))
    return Response(
        content=data,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="products.csv"'},
    )


@router.get("/products/xlsx")
def export_products_xlsx(
    ids: str | None = Query(default=None),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> Response:
    data = container.export_service.export_full_xlsx(_parse_ids(ids))
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="object_scraper_export.xlsx"'},
    )


@router.get("/images/csv")
def export_images_csv(
    ids: str | None = Query(default=None),
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> Response:
    data = container.export_service.export_images_csv(_parse_ids(ids))
    return Response(
        content=data,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="product_images.csv"'},
    )


@router.get("/jobs/csv")
def export_jobs_csv(
    container: AppContainer = Depends(get_container),  # noqa: B008
) -> Response:
    data = container.export_service.export_jobs_csv()
    return Response(
        content=data,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="scraping_jobs.csv"'},
    )
