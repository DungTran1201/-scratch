# Project Backlog – Object Scraper Dashboard

- **Document ID**: `PM-BKL-001`
- **Status**: `ACTIVE`
- **Last Updated**: `2026-12-23`
- **Owner**: `R02` (Product Owner) / `R01` (Orchestrator)

| Backlog ID | Title | Related Req | Priority | Target Milestone | Status |
| --- | --- | --- | --- | --- | --- |
| `BL-001` | Setup `.venv` (Python >=3.11), verify wheels & lock deps | `NFR-004` | `P1` | `M04` | `BACKLOG` |
| `BL-002` | Config loader, common sanitizers (SSRF/URL/formula), logging redaction | `NFR-001`, `NFR-004` | `P1` | `M04` | `BACKLOG` |
| `BL-003` | Pure BeautifulSoup4 extractor & 9-attribute normalizer + HTML fixtures | `FR-003`, `FR-004` | `P1` | `M04` | `BACKLOG` |
| `BL-004` | SQLite WAL persistence, migrations & startup recovery | `FR-005`, `NFR-002` | `P1` | `M04` | `BACKLOG` |
| `BL-005` | Excel input reader (`.xlsx`) & URL validation pipeline | `FR-001` | `P1` | `M04` | `BACKLOG` |
| `BL-006` | Playwright `sync_api` fetcher & safe image downloader | `FR-002` | `P1` | `M04` | `BACKLOG` |
| `BL-007` | Scraping Job worker, cancel token, retry backoff & monitoring views | `FR-006`, `NFR-002` | `P1` | `M04` | `BACKLOG` |
| `BL-008` | Product Catalog service & search/filter/detail UI | `FR-005` | `P1` | `M05`/`M06` | `BACKLOG` |
| `BL-009` | HTML5/CSS3/Vanilla JS + FastAPI/WebSocket Dashboard (overview, jobs, catalog, browser settings, sheets, logs) | `FR-006`, `NFR-003` | `P1` | `M06` | `COMPLETED` |
| `BL-010` | CSV/XLSX sanitized exporter (`pandas 3.x` + `openpyxl`) | `FR-007` | `P2` | `M07` | `BACKLOG` |
| `BL-011` | Google Sheets input reader & idempotent batch sync (`gspread`) | `FR-008` | `P2` | `M08` | `BACKLOG` |
| `BL-012` | Full QA suite, Security Review & Release Acceptance package | `NFR-005` | `P1` | `M09`/`M10` | `BACKLOG` |
