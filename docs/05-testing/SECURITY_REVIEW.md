# Security Review Report – V0.1 (FastAPI + Pure HTML5/CSS3/Vanilla JS)

- **Document ID**: `SR-MVP-001`
- **Date**: `2026-12-23`
- **Reviewed By**: `R09` (Security Reviewer)
- **Overall Security Gate (`QG-06`)**: `PASS` (`0` Critical / `0` High open)

## 1. Automated Security Checks
| Check | Command | Result |
| --- | --- | --- |
| Static security scan (`bandit`) | `.\.venv\Scripts\bandit.exe -r src -ll -q` | **PASS** (`EXIT=0`, `0` High / `0` Medium) |
| Ruff security rules (`S*`) | `.\.venv\Scripts\ruff.exe check src tests` | **PASS** (`EXIT=0`, `All checks passed!`) |
| Mypy static typing | `.\.venv\Scripts\mypy.exe src` | **PASS** (`EXIT=0`, `52 source files`) |
| Architecture, DOM XSS & CDN audit | Python AST + Frontend regex audit | **PASS** (`0` violations after JSDoc cleanup; zero `sqlite3`/`playwright`/`sqlalchemy`/`gspread` in `api/`/`main.py`; zero `innerHTML`/`outerHTML`/`document.write`; zero external CDN/React/Vue/Angular/Streamlit) |
| Security & contract tests | `.\.venv\Scripts\python.exe -m pytest -v` | **PASS** (`41/41 passed`) |

## 2. Security Control Verification Matrix
| Control | Status | Implementation Evidence |
| --- | --- | --- |
| SSRF Guard (initial URL & redirect) | `VERIFIED` | `common/url_guard.py` + `playwright_scraper.py` + HTTP `400` in `api/routes/scraping.py` (`test_url_guard_and_sanitizers.py`, `test_fastapi_api.py`) |
| Personal Chrome Profile Isolation | `VERIFIED` | `profile_manager.py` blocks `Google\Chrome\User Data` paths (`test_browser_profile_and_detector.py`) |
| DOM XSS Defense (HTML/JS Frontend) | `VERIFIED` | `frontend/js/components/ui.js` (`el()`, `textContent`, `safeHttpUrl()` allowlist `http:`/`https:`, `rel="noopener noreferrer"`) |
| SQL Injection Prevention | `VERIFIED` | 100% SQLAlchemy 2.x ORM parameterized queries + allowlisted sort columns (`repositories.py`, zero raw SQL concatenation) |
| CSV/XLSX/Sheets Formula Injection | `VERIFIED` | `sanitize_spreadsheet_cell()` + Google Sheets `RAW` mode (`test_export_and_sheets_contract.py`) |
| CORS & API Hygiene | `VERIFIED` | Origins configured via `CORS_ORIGINS`; zero ORM entities leaked (Pydantic v2 response schemas) |
| Secret Redaction & Repo Hygiene | `VERIFIED` | `SecretRedactionFilter` + `.gitignore` blocking `.env`, `.venv`, credentials, DB, logs, `BrowserProfile/` |
| Responsible Scraping (CAPTCHA / Access Control) | `VERIFIED` | `PlaywrightScraper` raises `BlockedError` cleanly without bypass logic |
| Google Sheets Least Privilege | `VERIFIED` | Scope `https://www.googleapis.com/auth/spreadsheets`; only path reference stored in `app_configuration` |

## 3. Notes / Low Findings
- Không có phát hiện Critical/High/Medium nào mở. Đã thay thế 2 lệnh `assert` trong `connection.py` và `api/routes/scraping.py` bằng kiểm tra lỗi runtime tường minh (`RuntimeError` / `HTTPException`).
- Khi chạy thực tế, bảo đảm `SCRAPER_ALLOW_LOCALHOST_FOR_TESTS=false` và đặt Service Account JSON bên ngoài repo Git.
