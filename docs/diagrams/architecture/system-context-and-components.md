# System Context, Container & Component Architecture

- **Diagram ID**: `DIAG-ARCH-001`
- **Category**: `architecture`
- **Mermaid Type**: `flowchart`
- **Linked Artifacts**: `SAD-001`, `PROJECT_STRUCTURE.md`, `capability-dependencies.yaml`, `ADR-0004`
- **Owner**: `R04` (Solution Architect)
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Thể hiện ranh giới hệ thống **Object Scraper Dashboard** và quan hệ phụ thuộc một chiều giữa **HTML5/CSS3/Vanilla JS Frontend**, **FastAPI Backend**, và các hệ thống ngoài.

## Diagram

```mermaid
flowchart TB
    USER["Operator / Product Owner (R02)"]
    FE["frontend/ (HTML5 + CSS3 + Vanilla JS)"]

    subgraph APP["Object Scraper Backend (Python 3.12 Modular Monolith)"]
        API["api/ + main.py (FastAPI REST & WebSocket)"]
        APPL["application/ (Use Cases & Facades)"]
        WORK["workers/ (Job Runner, Retry, Cancel)"]
        DOM["domain/ (Pure Entities & State Rules)"]
        INFRA["infrastructure/ (SQLAlchemy, Playwright, BS4, Export, Sheets)"]
        MON["monitoring/ (Logging, Redaction, Metrics)"]
        CFG["config/ (Env / AppSettings)"]
        COM["common/ (Errors, SSRF & Formula Sanitizers)"]
    end

    subgraph EXT["External Boundaries"]
        SQLDB[("SQLite DB (WAL Mode)")]
        XLSX["Excel Files (.xlsx / .csv)"]
        CHROME["Google Chrome Stable (Isolated Profile)"]
        WEBS["Product Websites (HTTP/HTTPS)"]
        GSHEETS["Google Sheets API v4"]
    end

    USER --> FE
    FE <-->|"REST /api/v1 & WS /ws/events"| API
    API --> APPL
    APPL --> DOM
    APPL --> WORK
    APPL --> INFRA
    WORK --> DOM
    WORK --> INFRA
    WORK --> MON
    INFRA --> DOM
    INFRA --> MON
    INFRA --> SQLDB
    INFRA --> XLSX
    INFRA --> CHROME
    CHROME --> WEBS
    INFRA --> GSHEETS
    CFG --> COM
    MON --> CFG
    DOM --> COM
```

## Notes
- `frontend/` không truy cập trực tiếp SQLite, Playwright hoặc Google Sheets.
- `api/` không import trực tiếp `sqlalchemy`, `sqlite3`, `playwright` hoặc `gspread`.
- `domain/` và `HtmlProductParser` không thực hiện network call.
