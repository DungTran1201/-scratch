# Milestones – Object Scraper Dashboard

- **Document ID**: `PM-MLS-001`
- **Status**: `ACTIVE` *(Không tự đặt ngày hoàn thành khi chưa có lịch duyệt bởi R02)*
- **Last Updated**: `2026-12-23`
- **Owner**: `R01` (Orchestrator) / `R02` (Product Owner)

| ID | Milestone | Objective & Scope | Deliverables | Dependencies | Acceptance Conditions | Status |
| --- | --- | --- | --- | --- | --- | --- |
| `M01` | Project Foundation | Dựng cấu trúc repo, governance, skills, policies, templates, workflows, pilot & validation | `AGENTS.md`, `.agents/`, `docs/00..08/`, Pilot & Final Report | None | Đạt `FWC-001`..`FWC-015` | `IN_REVIEW` |
| `M02` | Requirements & Architecture | Chốt đầy đủ yêu cầu nghiệp vụ, ADRs, schema DB và rà soát bảo mật thiết kế | SRS, Use Cases, SAD, DB Design, ADRs, Mermaid diagrams | `M01` | `QG-01`, `QG-02` pass; `R02` duyệt scope | `NOT_STARTED` |
| `M03` | UI/UX and Design | Wireframes chi tiết, Component Specs, Test Plan & Acceptance Plan | UI specs, Test Plan, Acceptance Plan, task READY | `M02` | `QG-03` (DoR) pass | `NOT_STARTED` |
| `M04` | Scraping Engine | Triển khai ingestion, Playwright, BS4, normalization, SQLite, worker | Wave 1–4 modules + unit tests | `M03` | `QG-04`, `QG-05` pass | `NOT_STARTED` |
| `M05` | Product Catalog | CRUD/search/filter/detail cho danh mục sản phẩm chuẩn hóa | `CatalogService`, SQLite queries, tests | `M04` | `TC-007` pass | `NOT_STARTED` |
| `M06` | Dashboard & Monitoring | HTML5/CSS3/Vanilla JS + FastAPI/WebSocket realtime jobs/logs/retry & Catalog | `frontend/`, `src/object_scraper/api/`, `test_fastapi_api.py`, `E2E-BROWSER-001` | `M04`, `M05` | `TC-011` pass | `TESTING_PASSED` |
| `M07` | Data Export | Xuất CSV/XLSX UTF-8 an toàn công thức | Export adapter + round-trip tests | `M05` | `TC-012` pass | `NOT_STARTED` |
| `M08` | Google Sheets Integration | Đọc input & batch upsert idempotent lên Sheets | `gspread` adapter + contract tests | `M05` | `TC-013` pass | `NOT_STARTED` |
| `M09` | Quality Assurance | Kiểm thử 7 cấp độ + Security Review | Test Report, Defect Reports, Security Review | `M06`, `M07`, `M08` | `QG-06` pass (`0` Crit/High) | `NOT_STARTED` |
| `M10` | Release | Nghiệm thu 4 cấp, hoàn thiện docs/runbook & phát hành | Acceptance Report, Deployment/Runbook, Changelog | `M09` | `QG-07` pass; `R02` ký duyệt | `NOT_STARTED` |
