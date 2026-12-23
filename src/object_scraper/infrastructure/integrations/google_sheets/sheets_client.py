"""Optional, independent Google Sheets API v4 adapter using gspread + google-auth."""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from object_scraper.common.errors import SheetsError, SheetsNotConfiguredError
from object_scraper.common.sanitizers import redact_secrets, sanitize_spreadsheet_cell
from object_scraper.domain.entities import ProductEntity
from object_scraper.domain.enums import SyncStatus
from object_scraper.domain.models import SyncResult

SHEET_HEADERS = [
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
    "scraping_status",
    "content_hash",
    "updated_at",
]

_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def _product_to_sheet_row(p: ProductEntity) -> list[Any]:
    return [
        str(sanitize_spreadsheet_cell(p.product_key)),
        str(sanitize_spreadsheet_cell(p.product_name)),
        str(sanitize_spreadsheet_cell(p.category)),
        str(sanitize_spreadsheet_cell(p.description)),
        str(sanitize_spreadsheet_cell(p.material)),
        str(sanitize_spreadsheet_cell(p.dimensions)),
        str(sanitize_spreadsheet_cell(p.weight)),
        str(sanitize_spreadsheet_cell(p.color)),
        str(sanitize_spreadsheet_cell(" | ".join(p.product_features))),
        str(sanitize_spreadsheet_cell(p.source_url)),
        str(sanitize_spreadsheet_cell(p.final_url)),
        str(sanitize_spreadsheet_cell(p.primary_image_url)),
        str(sanitize_spreadsheet_cell(p.scraping_status)),
        str(sanitize_spreadsheet_cell(p.content_hash)),
        str(sanitize_spreadsheet_cell(p.updated_at)),
    ]


def _default_client_factory(credentials_path: Path) -> Any:
    import gspread
    from google.oauth2.service_account import Credentials

    creds = Credentials.from_service_account_file(str(credentials_path), scopes=_SCOPES)
    return gspread.authorize(creds)


class GoogleSheetsClient:
    """Batched, idempotent Google Sheets synchronizer using RAW input mode."""

    def __init__(
        self,
        *,
        credentials_path: Path | None,
        client_factory: Callable[[Path], Any] | None = None,
        max_retries: int = 3,
        chunk_size: int = 200,
    ) -> None:
        self.credentials_path = credentials_path
        self._client_factory = client_factory or _default_client_factory
        self.max_retries = max_retries
        self.chunk_size = chunk_size

    def is_configured(self, spreadsheet_id: str) -> bool:
        return bool(
            spreadsheet_id.strip()
            and self.credentials_path is not None
            and self.credentials_path.is_file()
        )

    def _call_with_backoff(self, fn: Callable[[], Any]) -> Any:
        for attempt in range(1, self.max_retries + 2):
            try:
                return fn()
            except Exception as exc:
                status_code = getattr(getattr(exc, "response", None), "status_code", None)
                if status_code in {429, 500, 502, 503, 504} and attempt <= self.max_retries:
                    time.sleep(min(8.0, 0.5 * (2 ** (attempt - 1))))
                    continue
                if status_code in {401, 403, 404}:
                    raise SheetsError(
                        f"Google Sheets API access error (HTTP {status_code}). "
                        "Verify spreadsheet ID and that the Service Account has Editor access."
                    ) from exc
                raise SheetsError(redact_secrets(f"Google Sheets API error: {exc}")) from exc
        raise SheetsError("Exhausted Google Sheets retries.")

    def _open_worksheet(self, spreadsheet_id: str, worksheet_name: str) -> Any:
        if self.credentials_path is None or not self.credentials_path.is_file():
            raise SheetsNotConfiguredError(
                "Google Sheets credentials file is not configured or missing. "
                "Set GOOGLE_CREDENTIALS_PATH in .env (optional; core MVP works without it)."
            )
        if not spreadsheet_id.strip():
            raise SheetsNotConfiguredError("Google Spreadsheet ID is empty.")
        client = self._client_factory(self.credentials_path)
        spreadsheet = self._call_with_backoff(lambda: client.open_by_key(spreadsheet_id.strip()))
        try:
            ws = self._call_with_backoff(lambda: spreadsheet.worksheet(worksheet_name))
        except Exception:
            ws = self._call_with_backoff(
                lambda: spreadsheet.add_worksheet(
                    title=worksheet_name, rows=100, cols=len(SHEET_HEADERS)
                )
            )
        return ws

    def test_connection(self, spreadsheet_id: str, worksheet_name: str) -> str:
        ws = self._open_worksheet(spreadsheet_id, worksheet_name)
        return f"Connected to worksheet '{ws.title}'."

    def batch_upsert(
        self,
        *,
        spreadsheet_id: str,
        worksheet_name: str,
        products: list[ProductEntity],
        force: bool = False,
    ) -> SyncResult:
        if not self.is_configured(spreadsheet_id):
            raise SheetsNotConfiguredError(
                "Google Sheets is not configured. Provide a Service Account JSON path "
                "and Spreadsheet ID."
            )
        ws = self._open_worksheet(spreadsheet_id, worksheet_name)
        existing_rows: list[list[str]] = self._call_with_backoff(ws.get_all_values)

        if not existing_rows:
            self._call_with_backoff(
                lambda: ws.update(range_name="A1", values=[SHEET_HEADERS], value_input_option="RAW")
            )
            header_ok = True
            data_rows: list[list[str]] = []
        else:
            header = existing_rows[0]
            header_ok = header[: len(SHEET_HEADERS)] == SHEET_HEADERS
            if not header_ok:
                raise SheetsError(
                    "Worksheet header mismatch. Expected columns: " + ", ".join(SHEET_HEADERS)
                )
            data_rows = existing_rows[1:]

        key_idx = SHEET_HEADERS.index("product_key")
        hash_idx = SHEET_HEADERS.index("content_hash")
        index_map: dict[str, tuple[int, str]] = {}
        for offset, row in enumerate(data_rows):
            if len(row) > key_idx and row[key_idx]:
                existing_hash = row[hash_idx] if len(row) > hash_idx else ""
                index_map[row[key_idx]] = (offset + 2, existing_hash)

        updates: list[dict[str, Any]] = []
        inserts: list[list[Any]] = []
        skipped = 0
        for product in products:
            row_vals = _product_to_sheet_row(product)
            hit = index_map.get(product.product_key)
            if hit is not None:
                row_num, old_hash = hit
                if not force and old_hash == product.content_hash:
                    skipped += 1
                    continue
                updates.append({"range": f"A{row_num}", "values": [row_vals]})
            else:
                inserts.append(row_vals)

        for i in range(0, len(updates), self.chunk_size):
            update_chunk: list[dict[str, Any]] = updates[i : i + self.chunk_size]
            self._call_with_backoff(
                lambda c=update_chunk: ws.batch_update(c, value_input_option="RAW")  # type: ignore[misc]
            )
        for i in range(0, len(inserts), self.chunk_size):
            insert_chunk: list[list[Any]] = inserts[i : i + self.chunk_size]
            self._call_with_backoff(
                lambda c=insert_chunk: ws.append_rows(c, value_input_option="RAW")  # type: ignore[misc]
            )

        return SyncResult(
            status=SyncStatus.SUCCESS.value,
            spreadsheet_id=spreadsheet_id.strip(),
            worksheet_name=worksheet_name,
            total_candidates=len(products),
            inserted_count=len(inserts),
            updated_count=len(updates),
            skipped_count=skipped,
            failed_count=0,
        )
