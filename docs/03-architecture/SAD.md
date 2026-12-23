# Software Architecture Document (SAD) – V0.1

- **Document ID**: `SAD-V0.1-001`
- **Status**: `CURRENT` (cập nhật theo [ADR-0004](adrs/ADR-0004-fastapi-html-frontend-migration.md))
- **Owner**: `R04` (Solution Architect)

## 1. Architecture Style
**Modular Monolith + Layered Architecture + Frontend/Backend Separation**:
- **`frontend/`**: **HTML5 + CSS3 + Vanilla JavaScript** thuần (ES Modules, Fetch API, WebSocket API, offline Canvas charts, zero framework/CDN).
- **`src/object_scraper/main.py` & `api/`**: **FastAPI + Uvicorn + Pydantic v2 + WebSocketHub** (`/api/v1/*`, `/ws/events`, `/openapi.json`, StaticFiles serving `frontend/`).
- **`src/object_scraper/application/`**: Service facades (`AppContainer`, `BrowserService`, `ScrapingService`, `CatalogService`, `ExportService`, `SheetsService`).
- **`src/object_scraper/domain/`**: Pure Python entities, dataclasses, enums, normalization, Protocols — zero I/O, zero external frameworks.
- **`src/object_scraper/infrastructure/`**:
  - `browser/`: `ChromeDetector`, `BrowserProfileManager`, `BrowserLauncher`, `BrowserSession`, `BrowserHealthChecker`, `BrowserManager` (single owner command thread + non-blocking cached `BrowserHealth` snapshot).
  - `scraping/`: `PlaywrightScraper` (navigation + SSRF redirect validation + error classification).
  - `parsers/`: `HtmlProductParser` (pure offline BeautifulSoup4 + `lxml`, JSON-LD / OG / semantic tables / lazy images).
  - `database/`: **SQLAlchemy 2.x ORM** + SQLite `WAL`, `foreign_keys = ON`, `busy_timeout = 5000`, 8 tables + `schema_migrations`, idempotent migrations & startup recovery.
  - `exporters/`: CSV (`utf-8-sig`) & XLSX (`openpyxl`) với formula-injection escaping.
  - `integrations/google_sheets/`: `gspread` + `google-auth` (batch upsert `RAW` mode, optional/independent).
- **`src/object_scraper/workers/`**: `ScrapingWorker` background thread + cancellation token + retry backoff + `event_callback`.
- **`src/object_scraper/monitoring/`**, **`config/`**, **`common/`**: structured logging + secret redaction, `AppSettings`, error taxonomy, SSRF guard, sanitizers.

## 2. Concurrency & Non-Blocking Health Snapshot
- Playwright `sync_api` chỉ chạy trong duy nhất thread `object-scraper-browser-owner` thuộc `BrowserManager`.
- `BrowserManager` cache `_last_health` thread-safe sau mỗi `launch()`, `close()`, `verify_profile_path()`. Khi `GET /api/v1/browser/status` hoặc `/api/v1/dashboard/summary` poll trong lúc owner thread bận điều hướng, Backend trả snapshot ngay lập tức (`<1ms`), loại bỏ hoàn toàn deadlock và UI stall.
- SQLAlchemy sessions mở/commit/close theo từng operation (zero transaction held across browser/network/Sheets calls).

## 3. Diagrams & Specs
- [DIAG-ARCH-001: System Context & Components](../diagrams/architecture/system-context-and-components.md)
- [DIAG-ARCH-002: Application Layered Architecture](../diagrams/architecture/application-layered-architecture.md)
- [DIAG-SEQ-001: Scraping Job Management](../diagrams/sequence/scraping-job-management-seq.md)
- [DIAG-SEQ-002: Browser Automation](../diagrams/sequence/browser-automation-seq.md)
- [API Specification](API_SPECIFICATION.md) · [Frontend Specification](../04-design/FRONTEND_SPECIFICATION.md)
