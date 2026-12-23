# Project Roadmap – Object Scraper Dashboard

- **Document ID**: `PM-RDM-001`
- **Status**: `DRAFT` *(Không gắn ngày deadline giả định; sắp xếp theo thứ tự ưu tiên & dependencies chờ R02 duyệt lịch)*
- **Last Updated**: `2026-12-23`
- **Owner**: `R01` (Orchestrator) / `R02` (Product Owner)

| Sequence | Stage / Milestone | Focus | Dependencies | Gate |
| --- | --- | --- | --- | --- |
| 1 | `M01` – Project Foundation | Khảo sát, cấu trúc repo, governance, framework validation & pilot | None | Framework Report |
| 2 | `M02` – Requirements & Architecture | Chốt SRS chi tiết, Use Cases, SAD, DB Schema, ADRs (R02 duyệt) | `M01` | `QG-01`, `QG-02` |
| 3 | `M03` – UI/UX and Design | Wireframes chi tiết, Component Specs, Test Plan & Acceptance Plan | `M02` | `QG-03` |
| 4 | `M04` – Scraping Engine | Waves 1–4: config, logging, HTML extractor, normalization, SQLite, Playwright, worker | `M03` | `QG-04`, `QG-05` |
| 5 | `M05` – Product Catalog | Catalog service & SQLite query/filter/detail | `M04` (SQLite) | `QG-04`, `QG-05` |
| 6 | `M06` – Dashboard & Monitoring | Pure HTML5/CSS3/Vanilla JS + FastAPI/WebSocket UI: Jobs, realtime progress/logs, Cancel/Retry, Catalog UI | `M04`, `M05` | `QG-05` |
| 7 | `M07` – Data Export | Excel input reader & CSV/XLSX sanitized export | `M05` | `QG-05` |
| 8 | `M08` – Google Sheets Integration | Service Account auth, batch upsert idempotent, checkpoint, quota backoff | `M05` | `QG-05` |
| 9 | `M09` – Quality Assurance | Full 7-level testing (`python -m pytest` + FastAPI/WS + Chrome Stable `e2e`) & Security Review | `M06`, `M07`, `M08` | `QG-06` |
| 10 | `M10` – Release | Acceptance Report (R11), Docs/Runbook (R10), R02 Sign-off | `M09` | `QG-07` |
