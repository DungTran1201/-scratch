# Acceptance Report – Object Scraper Dashboard V0.1 (FastAPI + Pure HTML5/CSS3/Vanilla JS)

- **Document ID**: `ACC-V0.1-002`
- **Date**: `2026-12-23`
- **Prepared By**: `R11` (Acceptance Reviewer — single-agent stage-based switching, tách biệt vai trò với `R06`/`R12`/`R13`/`R14`)
- **Final Approval Authority**: **`R02` (Human Product Owner — Người dùng)**
- **Recommended Verdict**: **`ACCEPTED WITH CONDITIONS`** *(chờ bạn thực hiện đăng nhập Google thủ công `AC-BR-007` và ký duyệt cuối cùng `R02`)*

> **Trung thực tuyệt đối**:
> - Agent không tự xác nhận `ACCEPTED` cuối cùng thay cho `R02`.
> - `AC-BR-007` (đăng nhập Google thủ công lần đầu) không thể và không được tự động hóa — giữ `PENDING_MANUAL_USER_ACTION`.
> - Toàn bộ bằng chứng kỹ thuật đều từ lần chạy thực tế sau khi gỡ bỏ Streamlit (`streamlit_installed: False`).

## 1. Architecture Migration Verification (`ADR-0004`)
- **Frontend thuần HTML5 + CSS3 + Vanilla JS**: Đã triển khai `frontend/` (6 trang + shared shell + centralized `api-client.js` + `ws-client.js` + safe DOM `ui.js` + offline Canvas chart). Zero React/Vue/Angular/Next.js/Streamlit/CDN.
- **Backend FastAPI + Uvicorn + Pydantic v2 + SQLAlchemy 2.x + SQLite WAL**: `41/41 pytest` pass (`88%` coverage), `ruff`/`mypy`/`bandit` exit `0`.
- **Streamlit Removal**: Đã gỡ bỏ hoàn toàn khỏi `.venv`, `requirements.txt`, `pyproject.toml`, `src/`, `tests/`, `.agents/skills/`, và cập nhật governance/docs/diagrams.

## 2. Acceptance Criteria Verification Summary

### A. Browser & Profile (`AC-BR-*`)
| ID | Criteria | Status | Evidence |
| --- | --- | --- | --- |
| `AC-BR-001` | Phát hiện Google Chrome Stable | `VERIFIED` | `C:\Program Files\Google\Chrome\Application\chrome.exe` (`159.0.8154.113`) |
| `AC-BR-002` | Tạo persistent automation profile riêng | `VERIFIED` | `%LOCALAPPDATA%\ObjectScraper\BrowserProfile` |
| `AC-BR-003` | Launch cửa sổ Chrome thật từ FastAPI Backend | `VERIFIED` | `POST /api/v1/browser/launch` (`E2E-BROWSER-001`) |
| `AC-BR-004` | Xác minh đúng profile path qua `chrome://version` | `VERIFIED` | `...\ObjectScraper\BrowserProfile\Default` (`e2e_html_dashboard.png`) |
| `AC-BR-005` | Không tự chọn Chrome profile ngẫu nhiên | `VERIFIED` | `test_browser_profile_and_detector.py` |
| `AC-BR-006` | Duy trì profile & cookie qua lần khởi chạy lại | `VERIFIED` | `os_persist_test=ok_v01` survived fresh `BrowserManager` restart |
| `AC-BR-007` | Người dùng đăng nhập Google thủ công | `PENDING_MANUAL_USER_ACTION` | Chờ thao tác thủ công của `R02` |
| `AC-BR-008` | Không ảnh hưởng Chrome personal profiles & báo lỗi rõ | `VERIFIED` | `profile_manager.py` block guard + `remediation_hint` |

### B. Navigation & Scraping (`AC-NAV-*`, `AC-SCR-*`)
| ID | Criteria | Status | Evidence |
| --- | --- | --- | --- |
| `AC-NAV-001..006` | URL input trên HTML Dashboard → FastAPI → SSRF validation → Chrome navigate → ghi nhận `final_url` → WebSocket progress | `VERIFIED` | `test_fastapi_api.py`, `test_e2e_browser_001.py` (`/old-chair` → `/product/ergonomic-chair`, WS events `created`/`started`/`completed`/`browser.status.changed`) |
| `AC-SCR-001..007` | Trích xuất title, text, image URLs, metadata, JSON-LD, lưu source URL, không bịa thuộc tính thiếu | `VERIFIED` | `test_html_parser_and_normalization.py`, `E2E-BROWSER-001` (`Ghế Ergonomic MVP V0.1`, `Lưới thoáng khí & Nhôm đúc`, `Xám bạc`, `15.2 kg`) |

### C. Frontend, Data & Engineering (`AC-FE-*`, `AC-DATA-*`, `AC-ENG-*`)
| ID | Criteria | Status | Evidence |
| --- | --- | --- | --- |
| `AC-FE-001..004` | Dashboard metrics, Product Catalog, Scraping Manager (zero fake Pause/Resume), Browser Settings, Sheets, Logs | `VERIFIED` | `e2e_html_dashboard.png`, `e2e_html_products.png`, `test_fastapi_api.py` |
| `AC-DATA-001..005` | SQLAlchemy + SQLite WAL, CSV/XLSX UTF-8 tiếng Việt, dedup retry, formula guard | `VERIFIED` | `e2e_browser_001_export.xlsx`, `test_export_and_sheets_contract.py`, `test_database_and_worker.py` |
| `AC-ENG-001..005` | Layered boundaries, `41/41 pytest` (`88%`), `0` Crit/High defects, Security Review PASS | `VERIFIED` | [TEST_REPORT_MVP_V0.1.md](../05-testing/TEST_REPORT_MVP_V0.1.md), [SECURITY_REVIEW.md](../05-testing/SECURITY_REVIEW.md) |

## 3. Open Conditions Before Final `ACCEPTED`
1. **Manual Google Login (`AC-BR-007`)**: Mở `/pages/browser-settings.html`, nhấn **Launch Chrome**, tự đăng nhập Google (nếu cần sử dụng site yêu cầu phiên) trong cửa sổ Chrome automation.
2. **Optional Google Sheets Credentials**: Chỉ cấu hình khi bạn muốn bật đồng bộ Sheets (không ảnh hưởng core MVP).
3. **`R02` Final Sign-off**: Xác nhận nghiệm thu cuối cùng từ người dùng.
