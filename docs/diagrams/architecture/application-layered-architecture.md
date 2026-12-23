# Application Layered Architecture Diagram

- **Diagram ID**: `DIAG-ARCH-002`
- **Category**: `architecture`
- **Mermaid Type**: `flowchart`
- **Linked Artifacts**: `SAD-MVP-001`, `ADR-0001`, `ADR-0002`, `ADR-0003`, `ADR-0004`
- **Owner**: `R04` (Solution Architect)
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Thể hiện cấu trúc chi tiết `frontend/` (**HTML5 + CSS3 + Vanilla JavaScript**) và `src/object_scraper/` (**FastAPI + Layered Modular Monolith**).

## Diagram

```mermaid
flowchart TB
    subgraph FE["frontend/ (Pure HTML5 + CSS3 + Vanilla JS)"]
        PAGES["pages/ (dashboard, products, scraping, browser-settings, integrations, logs)"]
        APIC["js/api/api-client.js (Fetch REST)"]
        WSC["js/websocket/ws-client.js (WS + 3s Fallback)"]
        UIC["js/components/ui.js (Safe DOM + Canvas Chart)"]
    end

    subgraph API["src/object_scraper/api/ & main.py (FastAPI)"]
        MAIN["main.py (Lifespan, CORS, StaticFiles)"]
        RTR["routes/ (system, browser, scraping, products, dashboard, exports, google_sheets)"]
        SCH["schemas/ (Pydantic v2)"]
        HUB["websocket/hub.py (WebSocketHub /ws/events)"]
    end

    subgraph A["application/"]
        SVC["services/ (Browser, Scraping, Catalog, Export, Sheets)"]
        DTO["dto/"]
    end

    subgraph W["workers/"]
        WK["ScrapingWorker (Background Thread)"]
    end

    subgraph D["domain/ (Pure Python)"]
        DM["models/ & entities/"]
        DE["enums/ (JobStatus, ErrorType)"]
        DI["interfaces/ (Protocols)"]
    end

    subgraph I["infrastructure/"]
        BR["browser/ (ChromeDetector, ProfileMgr, Launcher, Session, Health, Manager)"]
        SC["scraping/ (PlaywrightScraper)"]
        PA["parsers/ (HtmlProductParser BS4)"]
        DB["database/ (SQLAlchemy 2.x + SQLite WAL)"]
        EX["exporters/ (CSV / XLSX)"]
        GS["integrations/google_sheets/ (gspread)"]
    end

    subgraph X["Cross-Cutting"]
        MN["monitoring/ (Logging & Redaction)"]
        CF["config/ (AppSettings)"]
        CM["common/ (Errors, SSRF, Sanitizers)"]
    end

    PAGES --> APIC & WSC & UIC
    APIC <-->|"REST /api/v1"| RTR
    WSC <-->|"WebSocket /ws/events"| HUB
    MAIN --> RTR & HUB
    RTR --> SCH & SVC
    SVC --> WK & DB & EX & GS & BR & DM
    WK --> BR & SC & PA & DB & MN & DE
    WK -->|"event_callback"| HUB
    BR & SC & DB & EX & GS --> MN & CM
    DB & PA & SC --> DM
    CF --> CM
    MN --> CF
```

## Notes
- `frontend/` chỉ giao tiếp Backend qua `/api/v1` REST và `/ws/events` WebSocket.
- `api/` và `main.py` cấm import `sqlalchemy`, `sqlite3`, `playwright`, `gspread`, hoặc `bs4`.
