"""Contract tests for CSV/XLSX Vietnamese exports, formula guards, and fake Google Sheets."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any

import pytest
from openpyxl import load_workbook

from object_scraper.common.errors import SheetsError, SheetsNotConfiguredError
from object_scraper.domain.entities import ProductEntity
from object_scraper.infrastructure.exporters.export_service import DataExporter
from object_scraper.infrastructure.integrations.google_sheets.sheets_client import (
    SHEET_HEADERS,
    GoogleSheetsClient,
)


def _sample_products() -> list[ProductEntity]:
    return [
        ProductEntity(
            id=1,
            product_key="key-001",
            source_url="https://shop.test/p1",
            final_url="https://shop.test/p1",
            product_name="Ghế gỗ sồi Việt Nam",
            description="=CMD|' /C calc'!A0",
            category="Nội thất",
            material="+Oak",
            dimensions="50x50x80 cm",
            weight="8.5 kg",
            color="Nâu tự nhiên",
            product_features=["Bền đẹp", "@HYPERLINK('x')"],
            raw_attributes={},
            attribute_sources={"material": "html_table"},
            primary_image_url="https://shop.test/img/1.jpg",
            scraping_status="complete",
            content_hash="hash-v1",
            created_at="2026-12-23T00:00:00Z",
            updated_at="2026-12-23T00:00:00Z",
            images=[
                {
                    "image_url": "https://shop.test/img/1.jpg",
                    "alt_text": "Ghế gỗ sồi",
                    "is_primary": 1,
                    "position": 0,
                    "source": "html_img",
                }
            ],
        )
    ]


@pytest.mark.contract
@pytest.mark.security
def test_csv_and_xlsx_roundtrip_vietnamese_and_formula_guard() -> None:
    exporter = DataExporter()
    products = _sample_products()

    csv_bytes = exporter.export_products_csv(products, bom=True)
    text = csv_bytes.decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(text)))
    assert len(rows) == 1
    assert rows[0]["product_name"] == "Ghế gỗ sồi Việt Nam"
    assert rows[0]["description"].startswith("'=CMD|")
    assert rows[0]["material"].startswith("'+Oak")

    xlsx_bytes = exporter.export_workbook_xlsx(products, results=[], jobs=[])
    wb = load_workbook(io.BytesIO(xlsx_bytes))
    assert "Products" in wb.sheetnames
    assert "Images" in wb.sheetnames
    assert "Export Info" in wb.sheetnames
    ws = wb["Products"]
    headers = [c.value for c in ws[1]]
    vals = [c.value for c in ws[2]]
    row_dict = dict(zip(headers, vals, strict=True))
    assert row_dict["product_name"] == "Ghế gỗ sồi Việt Nam"
    assert str(row_dict["description"]).startswith("'=CMD|")

    # Empty dataset still produces valid headers
    empty_csv = exporter.export_products_csv([]).decode("utf-8-sig")
    assert list(csv.DictReader(io.StringIO(empty_csv))) == []


class _FakeResponse:
    def __init__(self, status_code: int) -> None:
        self.status_code = status_code


class _FakeAPIError(Exception):
    def __init__(self, status_code: int) -> None:
        super().__init__(f"APIError {status_code}")
        self.response = _FakeResponse(status_code)


class _FakeWorksheet:
    def __init__(self, title: str, *, fail_once_429: bool = False, fail_403: bool = False) -> None:
        self.title = title
        self.rows: list[list[Any]] = []
        self.fail_once_429 = fail_once_429
        self.fail_403 = fail_403
        self.last_input_options: list[str] = []

    def get_all_values(self) -> list[list[Any]]:
        if self.fail_403:
            raise _FakeAPIError(403)
        if self.fail_once_429:
            self.fail_once_429 = False
            raise _FakeAPIError(429)
        return [list(r) for r in self.rows]

    def update(self, *, range_name: str, values: list[list[Any]], value_input_option: str) -> None:
        self.last_input_options.append(value_input_option)
        if not self.rows:
            self.rows = [list(v) for v in values]
        else:
            self.rows[0] = list(values[0])

    def append_rows(self, values: list[list[Any]], *, value_input_option: str) -> None:
        self.last_input_options.append(value_input_option)
        self.rows.extend(list(v) for v in values)

    def batch_update(self, data: list[dict[str, Any]], *, value_input_option: str) -> None:
        self.last_input_options.append(value_input_option)
        for item in data:
            row_idx = int(str(item["range"]).lstrip("A")) - 1
            self.rows[row_idx] = list(item["values"][0])


class _FakeSpreadsheet:
    def __init__(self, ws: _FakeWorksheet) -> None:
        self._ws = ws

    def worksheet(self, name: str) -> _FakeWorksheet:
        return self._ws


class _FakeGspreadClient:
    def __init__(self, ws: _FakeWorksheet) -> None:
        self._ws = ws

    def open_by_key(self, key: str) -> _FakeSpreadsheet:
        return _FakeSpreadsheet(self._ws)


@pytest.mark.contract
def test_google_sheets_unconfigured_and_idempotent_upsert(tmp_path: Path) -> None:
    unconf = GoogleSheetsClient(credentials_path=None)
    with pytest.raises(SheetsNotConfiguredError):
        unconf.batch_upsert(spreadsheet_id="", worksheet_name="Products", products=[])

    creds = tmp_path / "dummy_sa.json"
    creds.write_text("{}", encoding="utf-8")
    ws = _FakeWorksheet("Products", fail_once_429=True)
    client = GoogleSheetsClient(
        credentials_path=creds,
        client_factory=lambda _p: _FakeGspreadClient(ws),
        max_retries=2,
    )
    products = _sample_products()
    r1 = client.batch_upsert(
        spreadsheet_id="sheet123", worksheet_name="Products", products=products
    )
    assert r1.inserted_count == 1
    assert r1.updated_count == 0
    assert r1.skipped_count == 0
    assert ws.rows[0] == SHEET_HEADERS
    assert all(opt == "RAW" for opt in ws.last_input_options)

    # Second run skips unchanged row
    r2 = client.batch_upsert(
        spreadsheet_id="sheet123", worksheet_name="Products", products=products
    )
    assert r2.inserted_count == 0
    assert r2.updated_count == 0
    assert r2.skipped_count == 1

    # HTTP 403 fails clearly
    ws_403 = _FakeWorksheet("Products", fail_403=True)
    client_403 = GoogleSheetsClient(
        credentials_path=creds,
        client_factory=lambda _p: _FakeGspreadClient(ws_403),
    )
    with pytest.raises(SheetsError, match="403"):
        client_403.batch_upsert(
            spreadsheet_id="sheet123", worksheet_name="Products", products=products
        )
