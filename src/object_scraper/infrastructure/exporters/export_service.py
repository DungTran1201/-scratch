"""Safe CSV and XLSX exporters with UTF-8 Vietnamese support and formula-injection defense."""

from __future__ import annotations

import csv
import io
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

from object_scraper.common.sanitizers import sanitize_spreadsheet_cell
from object_scraper.common.time_utils import utc_now_iso
from object_scraper.domain.entities import (
    ProductEntity,
    ScrapingJobEntity,
    ScrapingResultEntity,
)

PRODUCT_EXPORT_HEADERS = [
    "id",
    "product_key",
    "product_name",
    "category",
    "description",
    "material",
    "dimensions",
    "weight",
    "color",
    "product_features",
    "source_url",
    "final_url",
    "primary_image_url",
    "all_image_urls",
    "image_count",
    "scraping_status",
    "created_at",
    "updated_at",
]

IMAGE_EXPORT_HEADERS = [
    "product_id",
    "product_name",
    "source_url",
    "image_url",
    "alt_text",
    "is_primary",
    "position",
    "source",
]

RESULT_EXPORT_HEADERS = [
    "id",
    "job_item_id",
    "product_id",
    "initial_url",
    "final_url",
    "page_title",
    "meta_description",
    "raw_html_bytes",
    "status",
    "scraped_at",
]

JOB_EXPORT_HEADERS = [
    "id",
    "status",
    "total_items",
    "completed_items",
    "failed_items",
    "created_at",
    "started_at",
    "completed_at",
    "error_summary",
]


def _product_to_row(p: ProductEntity) -> list[object]:
    img_urls = [str(i.get("image_url") or "") for i in p.images if i.get("image_url")]
    return [
        sanitize_spreadsheet_cell(p.id),
        sanitize_spreadsheet_cell(p.product_key),
        sanitize_spreadsheet_cell(p.product_name),
        sanitize_spreadsheet_cell(p.category),
        sanitize_spreadsheet_cell(p.description),
        sanitize_spreadsheet_cell(p.material),
        sanitize_spreadsheet_cell(p.dimensions),
        sanitize_spreadsheet_cell(p.weight),
        sanitize_spreadsheet_cell(p.color),
        sanitize_spreadsheet_cell(" | ".join(p.product_features)),
        sanitize_spreadsheet_cell(p.source_url),
        sanitize_spreadsheet_cell(p.final_url),
        sanitize_spreadsheet_cell(p.primary_image_url),
        sanitize_spreadsheet_cell(" | ".join(img_urls)),
        sanitize_spreadsheet_cell(len(img_urls)),
        sanitize_spreadsheet_cell(p.scraping_status),
        sanitize_spreadsheet_cell(p.created_at),
        sanitize_spreadsheet_cell(p.updated_at),
    ]


def _image_rows(products: list[ProductEntity]) -> list[list[object]]:
    rows: list[list[object]] = []
    for p in products:
        for img in p.images:
            rows.append(
                [
                    sanitize_spreadsheet_cell(p.id),
                    sanitize_spreadsheet_cell(p.product_name),
                    sanitize_spreadsheet_cell(p.source_url),
                    sanitize_spreadsheet_cell(img.get("image_url")),
                    sanitize_spreadsheet_cell(img.get("alt_text")),
                    sanitize_spreadsheet_cell("YES" if img.get("is_primary") else "NO"),
                    sanitize_spreadsheet_cell(img.get("position", 0)),
                    sanitize_spreadsheet_cell(img.get("source")),
                ]
            )
    return rows


def _result_rows(results: list[ScrapingResultEntity]) -> list[list[object]]:
    return [
        [
            sanitize_spreadsheet_cell(r.id),
            sanitize_spreadsheet_cell(r.job_item_id),
            sanitize_spreadsheet_cell(r.product_id),
            sanitize_spreadsheet_cell(r.initial_url),
            sanitize_spreadsheet_cell(r.final_url),
            sanitize_spreadsheet_cell(r.page_title),
            sanitize_spreadsheet_cell(r.meta_description),
            sanitize_spreadsheet_cell(r.raw_html_bytes),
            sanitize_spreadsheet_cell(r.status),
            sanitize_spreadsheet_cell(r.scraped_at),
        ]
        for r in results
    ]


def _job_rows(jobs: list[ScrapingJobEntity]) -> list[list[object]]:
    return [
        [
            sanitize_spreadsheet_cell(j.id),
            sanitize_spreadsheet_cell(j.status),
            sanitize_spreadsheet_cell(j.total_items),
            sanitize_spreadsheet_cell(j.completed_items),
            sanitize_spreadsheet_cell(j.failed_items),
            sanitize_spreadsheet_cell(j.created_at),
            sanitize_spreadsheet_cell(j.started_at),
            sanitize_spreadsheet_cell(j.completed_at),
            sanitize_spreadsheet_cell(j.error_summary),
        ]
        for j in jobs
    ]


def _to_csv_bytes(headers: list[str], rows: list[list[object]], *, bom: bool = True) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows(rows)
    encoding = "utf-8-sig" if bom else "utf-8"
    return buf.getvalue().encode(encoding)


def _write_sheet(
    wb: Workbook,
    title: str,
    headers: list[str],
    rows: list[list[object]],
    *,
    first: bool = False,
) -> None:
    ws = wb.active if first else wb.create_sheet()
    if ws is None:
        raise RuntimeError("Workbook has no active worksheet.")
    ws.title = title[:31]
    ws.append(headers)
    header_font = Font(bold=True)
    for col_idx in range(1, len(headers) + 1):
        ws.cell(row=1, column=col_idx).font = header_font
    for row in rows:
        ws.append(row)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col_idx, header in enumerate(headers, start=1):
        max_len = len(header)
        for r in rows[:200]:
            cell_text = str(r[col_idx - 1]) if col_idx - 1 < len(r) else ""
            if len(cell_text) > max_len:
                max_len = len(cell_text)
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max(12, max_len + 2), 60)
    for row_cells in ws.iter_rows(min_row=2):
        for cell in row_cells:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


class DataExporter:
    """Exports products, images, scraping results, and job reports to CSV and XLSX bytes."""

    def export_products_csv(self, products: list[ProductEntity], *, bom: bool = True) -> bytes:
        rows = [_product_to_row(p) for p in products]
        return _to_csv_bytes(PRODUCT_EXPORT_HEADERS, rows, bom=bom)

    def export_images_csv(self, products: list[ProductEntity], *, bom: bool = True) -> bytes:
        return _to_csv_bytes(IMAGE_EXPORT_HEADERS, _image_rows(products), bom=bom)

    def export_results_csv(self, results: list[ScrapingResultEntity], *, bom: bool = True) -> bytes:
        return _to_csv_bytes(RESULT_EXPORT_HEADERS, _result_rows(results), bom=bom)

    def export_jobs_csv(self, jobs: list[ScrapingJobEntity], *, bom: bool = True) -> bytes:
        return _to_csv_bytes(JOB_EXPORT_HEADERS, _job_rows(jobs), bom=bom)

    def export_workbook_xlsx(
        self,
        products: list[ProductEntity],
        *,
        results: list[ScrapingResultEntity] | None = None,
        jobs: list[ScrapingJobEntity] | None = None,
    ) -> bytes:
        wb = Workbook()
        _write_sheet(
            wb,
            "Products",
            PRODUCT_EXPORT_HEADERS,
            [_product_to_row(p) for p in products],
            first=True,
        )
        _write_sheet(wb, "Images", IMAGE_EXPORT_HEADERS, _image_rows(products))
        if results is not None:
            _write_sheet(wb, "Scraping Results", RESULT_EXPORT_HEADERS, _result_rows(results))
        if jobs is not None:
            _write_sheet(wb, "Job Reports", JOB_EXPORT_HEADERS, _job_rows(jobs))
        _write_sheet(
            wb,
            "Export Info",
            ["exported_at_utc", "product_count", "image_count", "result_count", "job_count"],
            [
                [
                    utc_now_iso(),
                    len(products),
                    sum(len(p.images) for p in products),
                    len(results) if results is not None else 0,
                    len(jobs) if jobs is not None else 0,
                ]
            ],
        )
        out = io.BytesIO()
        wb.save(out)
        return out.getvalue()

    def write_bytes_atomic(self, target_path: Path, data: bytes) -> Path:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = target_path.with_suffix(target_path.suffix + ".tmp")
        tmp_path.write_bytes(data)
        tmp_path.replace(target_path)
        return target_path
