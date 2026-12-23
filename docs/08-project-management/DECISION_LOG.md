# Decision Log – Object Scraper Dashboard

- **Document ID**: `PM-DEC-001`
- **Status**: `ACTIVE`
- **Last Updated**: `2026-12-23`
- **Owner**: `R01` (Orchestrator) / `R02` (Product Owner)

| Decision ID | Date | Type | Summary | Decided By | Status |
| --- | --- | --- | --- | --- | --- |
| `DEC-001` | `2026-12-23` | `ARCHITECTURE` | Giữ **Modular Monolith + Layered Architecture** (8 subpackages) + SQLite WAL + worker thread; không dùng Microservices/Celery/Vector DB/RAG/Multi-Agent Infra | Task Mandate (R02) | `APPROVED` |
| `DEC-002` | `2026-12-23` | `GOVERNANCE` | Giữ nguyên `docs/agent-foundation/` làm snapshot lịch sử; di chuyển `artifact-matrix.yaml` và `capability-dependencies.yaml` sang `.agents/governance/` và chuẩn hóa 14 skills (gồm `data-export`) | `R01` (Framework upgrade) | `APPROVED` |
| `DEC-003` | `2026-12-23` | `GOVERNANCE` | Ghi rõ môi trường single-agent dùng *stage-based role switching*; chỉ `R02` (Người dùng) có quyền duyệt cuối cùng phạm vi, `WAIVED` và Release | Task Mandate (R02) | `APPROVED` |
| `DEC-004` | `2026-12-23` | `QUALITY` | Đề xuất ngưỡng coverage `>=85%` cho logic rủi ro cao, poll `2s`, max image `10 MB` (trạng thái `PROPOSED` chờ R02 xác nhận) | `R08` (Recommended) | `PROPOSED` |
| `DEC-005` | `2026-12-23` | `ARCHITECTURE` | Chuyển runtime browser MVP V0.1 sang **Installed Google Chrome Stable** (`C:\Program Files\Google\Chrome\Application\chrome.exe`) + persistent profile cô lập (`ADR-0001`), cấm fallback Chromium bundled | `R02` (User Mandate) | `APPROVED` |
| `DEC-006` | `2026-12-23` | `ARCHITECTURE` | Dùng dedicated single-owner command thread cho `BrowserManager` (`ADR-0002`) và SQLite WAL + optional independent Google Sheets sync (`ADR-0003`) | `R04` | `APPROVED` |
