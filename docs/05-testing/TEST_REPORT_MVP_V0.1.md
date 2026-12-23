# Test Report – Object Scraper Dashboard V0.1 (FastAPI + HTML5/CSS3/Vanilla JS)

- **Document ID**: `TR-V0.1-002`
- **Date**: `2026-12-23`
- **Executed By**: `R08` (QA Engineer, single-agent stage-based switching)
- **Environment**: Windows 10, `.venv` Python `3.12.9`, Google Chrome Stable `159.0.8154.113`, isolated profile `%LOCALAPPDATA%\ObjectScraper\BrowserProfile`
- **Quality Gate (`QG-06`)**: **`PASS`** (`0` Critical/High defects open, `0` security findings open)

## 1. Execution Summary
| Check / Level | Command | Result |
| --- | --- | --- |
| Ruff lint (`E, F, I, UP, B, SIM, S`) | `.\.venv\Scripts\ruff.exe check src tests` | **PASS** (`All checks passed!`, `EXIT=0`) |
| Mypy strict static typing | `.\.venv\Scripts\mypy.exe src` | **PASS** (`Success: no issues found in 52 source files`, `EXIT=0`) |
| Bandit security scan | `.\.venv\Scripts\bandit.exe -r src -ll -q` | **PASS** (`EXIT=0`) |
| Full Pytest Suite (Unit + Contract + Integration + FastAPI/WS + Real Chrome E2E) | `.\.venv\Scripts\python.exe -m pytest -v --cov=object_scraper --cov-report=term-missing` | **PASS** (`41 passed, 0 failed, 1 warning in 14.00s`) |

## 2. Coverage Summary
- **Total Coverage**: **`88%`** (`2828` statements, `328` missed)
- Highlighted modules: `common/{errors,sanitizers,time_utils}.py` `100%`, `domain/{entities,enums,interfaces,models}.py` `100%`, `infrastructure/database/orm_models.py` `100%`, `monitoring/logging_setup.py` `100%`, `main.py` `96%`, `infrastructure/database/{connection,repositories}.py` `94%`, `infrastructure/exporters/export_service.py` `92%`, `application/services/app_services.py` `91%`.
- Note: Warning duy nhất đến từ `StarletteDeprecationWarning` của `TestClient` (khuyến nghị `httpx2` trong tương lai — không phải lỗi code dự án).

## 3. Defects Found & Fixed During This Verification
1. **`DEF-001` (Fixed — Real Deadlock in `BrowserManager.get_health`)**: Khi trang HTML Dashboard mở trong Chrome (chạy trên owner thread của `BrowserManager`) gọi `/api/v1/browser/status` / `/api/v1/dashboard/summary`, `get_health(verify_via_version_page=False)` cũ xếp lệnh vào cùng queue đơn thread gây timeout 20–30s. **Fix**: Thêm `_last_health` snapshot cache thread-safe + `_offline_health()` non-blocking trong `browser_manager.py`. Xác minh lại qua `E2E-BROWSER-001` pass hoàn toàn trong `14.00s`.
2. **`DEF-002` (Fixed — Test assertions mismatch)**: `test_database_and_worker.py` gọi tên cũ `search_products()` thay vì `list_products()`; `test_fastapi_api.py` mong đợi `"FAILED"` thay vì `"NOT_CONFIGURED"` khi Google Sheets chưa cấu hình. Đã sửa khớp contract.

## 4. Saved Visual & Data Evidence
- [e2e_html_dashboard.png](evidence/e2e_html_dashboard.png) — HTML5 Dashboard thật render với dữ liệu FastAPI + `Realtime: connected` + `Browser: Connected` (`159.0.8154.113`, `C:\Users\PC\AppData\Local\ObjectScraper\BrowserProfile\Default`) + Canvas chart + Recent Activities.
- [e2e_html_products.png](evidence/e2e_html_products.png) — HTML5 Product Catalog thật render thumbnail & tiếng Việt UTF-8 đầy đủ.
- [e2e_browser_001_product.png](evidence/e2e_browser_001_product.png) — Trang sản phẩm kiểm thử cục bộ chụp từ Google Chrome Stable thật.
- [e2e_browser_001_export.xlsx](evidence/e2e_browser_001_export.xlsx) — File XLSX xuất từ `/api/v1/exports/products/xlsx` đã verify round-trip tiếng Việt UTF-8.
