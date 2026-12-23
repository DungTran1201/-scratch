# Task Tracking – Object Scraper Dashboard

- **Document ID**: `PM-TSK-001`
- **Status**: `ACTIVE`
- **Last Updated**: `2026-12-23`
- **Owner**: `R01` (Orchestrator)

Đầy đủ 13 trường chuẩn và enum 9 trạng thái (`BACKLOG`, `READY`, `IN_PROGRESS`, `IN_REVIEW`, `BLOCKED`, `TESTING`, `ACCEPTANCE`, `COMPLETED`, `CANCELLED`) theo [project-management-standards.md](../../.agents/policies/project-management-standards.md).

| Task ID | Title | Description | Related Req IDs | Assigned Role | Priority | Status | Dependencies | Planned Phase | Acceptance Criteria | Evidence | Created Date | Updated Date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `TSK-000` | Build Project Engineering Framework | Dựng cấu trúc repo, governance, roles, skills, policies, templates, workflows, diagrams, PM, validation & pilot | `N/A (Framework)` | `R01` | `P1` | `IN_REVIEW` | None | `P00` | Đạt `FWC-001`..`FWC-015` | Final report + validator log | `2026-12-23` | `2026-12-23` |
| `TSK-001` | Config, Common Sanitizers & Env Setup | Tạo `.venv` >=3.11, cài deps, implement `config/` & `common/` (SSRF/formula sanitizers) | `NFR-001`, `NFR-004` | `R06` | `P1` | `BACKLOG` | `TSK-000`, `M02` | `P04` | `TC-002`, `TC-014` pass | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-002` | Structured Logging & Secret Redaction | Implement `monitoring/` structured log formatter & `SecretRedactionFilter` | `NFR-001` | `R06` | `P1` | `BACKLOG` | `TSK-001` | `P04` | Token bị redact `[REDACTED]` (`TC-014`) | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-003` | Pure HTML & Image Extractor (BS4) | Viết parser thuần `(html, base_url)` JSON-LD/OG/HTML + image resolver | `FR-003` | `R06` | `P1` | `BACKLOG` | `TSK-001` | `P04` | `TC-004`, `TC-005` pass offline | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-004` | Product Normalizer & Dedup Rules | Chuẩn hóa 9 thuộc tính, `product_key`, `content_hash`, quality flags | `FR-004` | `R07` | `P1` | `BACKLOG` | `TSK-001` | `P04` | `TC-006` pass offline | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-005` | Excel Input Reader (`.xlsx`) | Đọc file Excel danh sách URL, lọc dòng trống & trùng lặp | `FR-001` | `R06` | `P1` | `BACKLOG` | `TSK-001` | `P04` | `TC-001` pass | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-006` | Playwright Fetcher & Image Downloader | Fetch bằng `playwright.sync_api` qua SSRF/robots guard; tải ảnh an toàn | `FR-002` | `R06` | `P1` | `BACKLOG` | `TSK-001`, `TSK-002` | `P04` | `TC-002`, `TC-003` pass | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-007` | SQLite Persistence & Catalog Service | Migrations, WAL repositories, `CatalogService` search/filter/detail | `FR-005`, `NFR-002` | `R07` | `P1` | `BACKLOG` | `TSK-001`, `TSK-002`, `TSK-004` | `P04` | `TC-007` pass trên DB tạm | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-008` | Scraping Job Manager & Worker Runner | State machine, worker thread, rate limit, cancel, retry & recovery | `FR-006`, `NFR-002` | `R06` | `P1` | `BACKLOG` | `TSK-003`, `TSK-004`, `TSK-006`, `TSK-007` | `P05` | `TC-008`, `TC-009`, `TC-010` pass | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-009` | CSV/XLSX Sanitized Export | Xuất CSV `utf-8-sig`/`utf-8` và XLSX `openpyxl` chống formula injection | `FR-007`, `NFR-001` | `R07` | `P2` | `BACKLOG` | `TSK-007` | `P05` | `TC-012` pass | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-010` | Google Sheets Read & Batch Sync | `gspread` adapter idempotent theo `content_hash`, `RAW`, backoff 429/5xx | `FR-008`, `NFR-001` | `R07` | `P2` | `BACKLOG` | `TSK-007` | `P05` | `TC-013` pass với fake client | Pending | `2026-12-23` | `2026-12-23` |
| `TSK-011` | FastAPI + HTML5/CSS3/Vanilla JS Dashboard UI | 6 HTML pages, Fetch API client, WebSocket hub + 3s fallback, offline Canvas chart | `FR-005`, `FR-006`, `NFR-003` | `R12`, `R13` | `P1` | `TESTING` | `TSK-008`, `TSK-009`, `TSK-010` | `P05` | `TC-011` + `E2E-BROWSER-001` pass | `e2e_html_dashboard.png`, `41/41 pytest` | `2026-12-23` | `2026-12-23` |
| `TSK-012` | Full QA, Security Review & Acceptance | Chạy 7-level testing, `SR-001` code review, docs & RTM sign-off | `NFR-001`, `NFR-005` | `R08` | `P1` | `BACKLOG` | `TSK-011` | `P06` | `QG-06`, `QG-07` pass | Pending | `2026-12-23` | `2026-12-23` |
