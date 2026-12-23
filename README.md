# Object Scraper Dashboard – V0.1

Ứng dụng thu thập và quản lý dữ liệu sản phẩm với kiến trúc **Frontend/Backend Separation**:
- **Frontend**: **HTML5 + CSS3 + Vanilla JavaScript** thuần (Fetch API, WebSocket API, offline Canvas charts, zero CDN/framework).
- **Backend**: **Python 3.12 + FastAPI + Uvicorn + Pydantic v2 + SQLAlchemy 2.x + SQLite (WAL)**.
- **Browser Automation**: **Google Chrome Stable thật** qua **Playwright (`playwright.sync_api`)** với isolated persistent profile (`%LOCALAPPDATA%\ObjectScraper\BrowserProfile`).
- **Extraction / Export / Sync**: BeautifulSoup4 + `lxml`, Pandas + OpenPyXL (UTF-8 tiếng Việt, chống formula injection), Google Sheets (`gspread` + `google-auth`, tùy chọn độc lập).

> **Trạng thái**: **V0.1 (FastAPI + HTML5/CSS3/Vanilla JS) đã triển khai & kiểm thử** (`41/41 pytest` pass gồm `E2E-BROWSER-001` trên Uvicorn + HTML Dashboard + WebSocket + Google Chrome Stable `159.0.8154.113`, `88%` coverage, `ruff`/`mypy`/`bandit` exit `0`). Xem [MVP_V0.1_ACCEPTANCE_REPORT.md](docs/06-acceptance/MVP_V0.1_ACCEPTANCE_REPORT.md) (`ACCEPTED WITH CONDITIONS` — chờ bạn xác minh thủ công đăng nhập Google `AC-BR-007` và phê duyệt cuối `R02`).

## Khởi chạy nhanh (Windows PowerShell 5.1)

```powershell
# 1. Cài đặt môi trường (nếu chưa chạy)
.\setup.bat

# 2. Khởi chạy FastAPI server (phục vụ cả REST /api/v1, WebSocket /ws/events & HTML Frontend)
.\.venv\Scripts\python.exe -m uvicorn object_scraper.main:app --host 127.0.0.1 --port 8000
```

Mở trình duyệt tại:
- Dashboard: `http://127.0.0.1:8000/` (chuyển hướng sang `/pages/dashboard.html`)
- OpenAPI Swagger UI: `http://127.0.0.1:8000/docs`

Kiểm thử & kiểm tra chất lượng (luôn dùng `.venv\Scripts\python.exe -m pytest` — **tránh** `pytest.exe` Python 3.8 toàn cục):

```powershell
.\.venv\Scripts\ruff.exe check src tests
.\.venv\Scripts\ruff.exe format --check src tests
.\.venv\Scripts\mypy.exe src
.\.venv\Scripts\bandit.exe -r src -ll
.\.venv\Scripts\python.exe -m pytest -v
```

## Cấu trúc chính

- `AGENTS.md` & `.agents/` — Hệ thống governance (`14` roles `R01–R14`, `15` skills, `10` policies, `12` templates, `7` governance YAMLs, `6` workflows).
- `frontend/` — **HTML5 + CSS3 + Vanilla JS** thuần: `index.html`, `pages/` (6 trang: Dashboard, Product Catalog, Scraping Manager, Browser Settings, Google Sheets, System Logs), `css/`, `js/` (`api-client.js`, `ws-client.js`, `ui.js`, `app.js`, `pages/`), `assets/icons/logo.svg`.
- `src/object_scraper/` — **Modular Monolith + Layered Architecture**: `main.py`, `api/` (`routes/`, `schemas/`, `dependencies/`, `websocket/`), `application/`, `domain/`, `infrastructure/` (`browser/`, `scraping/`, `parsers/`, `database/` SQLAlchemy 2.x, `exporters/`, `integrations/google_sheets/`), `workers/`, `monitoring/`, `config/`, `common/`.
- `tests/` — `unit/`, `contract/`, `integration/` (SQLAlchemy WAL + FastAPI/WebSocket), `e2e/` (`E2E-BROWSER-001` trên FastAPI + HTML + Chrome Stable thật), `fixtures/`.
- `docs/` — Requirements, Architecture/ADRs (`ADR-0001..0004`), Diagrams (Mermaid), Testing/Security Reports & Screenshots, Acceptance Reports, Deployment/User Guides, Project Management.

## Tài liệu trọng tâm

- [Hướng dẫn sử dụng, Browser Profile, Google Sheets & Xử lý sự cố](docs/07-deployment/USER_AND_OPERATIONS_GUIDE.md)
- [Báo cáo thiết lập môi trường](docs/07-deployment/ENVIRONMENT_SETUP_REPORT.md)
- [Báo cáo kiểm thử V0.1](docs/05-testing/TEST_REPORT_MVP_V0.1.md)
- [Báo cáo bảo mật](docs/05-testing/SECURITY_REVIEW.md)
- [Báo cáo nghiệm thu V0.1](docs/06-acceptance/MVP_V0.1_ACCEPTANCE_REPORT.md)
- [ADR-0004: FastAPI + HTML Frontend Migration](docs/03-architecture/adrs/ADR-0004-fastapi-html-frontend-migration.md)
- [SAD](docs/03-architecture/SAD.md) · [Diagrams](docs/diagrams/README.md)
