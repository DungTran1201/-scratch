# Requirement Traceability Matrix (RTM) – MVP V0.1

- **Document ID**: `RTM-MVP-001`
- **Status**: `UPDATED_MVP_V0.1`
- **Date**: `2026-12-23`
- **Owner**: `R03` / `R11`

| Req ID | AC IDs | Layer / Module | Test / Verification | Status (R11) | Evidence |
| --- | --- | --- | --- | --- | --- |
| `FR-001` (Browser Profile) | `AC-BR-001`..`006`, `008`..`010` | `infrastructure/browser/`, `settings/view.py` | `test_browser_profile_and_detector.py`, `test_e2e_browser_001.py` | `ACCEPTED` | `TR-MVP-001`, Chrome `159.0.8154.113`, `chrome://version` verified |
| `FR-001` (Manual Google Login) | `AC-BR-007` | Persistent profile `BrowserProfile` | Manual user login verification | `IN_REVIEW` | Chờ người dùng đăng nhập Google thủ công xác nhận |
| `FR-002` (URL Input) | `AC-URL-001`..`007` | `common/url_guard.py`, `playwright_scraper.py`, `scraping_manager/` | `test_url_guard_and_sanitizers.py`, `test_e2e_browser_001.py`, `test_ui_apptest.py` | `ACCEPTED` | `TR-MVP-001`, 302 redirect verified |
| `FR-003` (Web Scraping) | `AC-SCR-001`..`007` | `parsers/html_parser.py`, `domain/normalization.py` | `test_html_parser_and_normalization.py`, `test_e2e_browser_001.py` | `ACCEPTED` | `TR-MVP-001`, `e2e_browser_001_product.png` |
| `FR-004` (Product Catalog) | `AC-UI-005`, `AC-DATA-001` | `application/services/`, `product_catalog/` | `test_ui_apptest.py`, `test_e2e_browser_001.py` | `ACCEPTED` | `TR-MVP-001` |
| `FR-005` (Dashboard & Jobs) | `AC-UI-001`..`004` | `dashboard/`, `scraping_manager/`, `workers/` | `test_database_and_worker.py`, `test_ui_apptest.py`, `test_e2e_browser_001.py` | `ACCEPTED` | `TR-MVP-001` |
| `FR-006` (Data Management) | `AC-DATA-001`..`005` | `database/`, `exporters/` | `test_database_and_worker.py`, `test_export_and_sheets_contract.py`, `test_e2e_browser_001.py` | `ACCEPTED` | `e2e_browser_001_export.xlsx`, `TR-MVP-001` |
| `FR-007` (Google Sheets) | `AC-ENG-001`, `AC-ENG-005` | `integrations/google_sheets/`, `settings/` | `test_export_and_sheets_contract.py` (fake `gspread`) | `ACCEPTED` | Contract tests pass; live Sheets sync chờ user cung cấp credentials |
| `NFR-001`..`NFR-005` | `AC-ENG-001`..`006` | All layers + docs | `ruff`, `mypy`, `bandit`, AST audit, `TR-MVP-001`, `SR-MVP-001` | `ACCEPTED` | `TR-MVP-001`, `SR-MVP-001` |
