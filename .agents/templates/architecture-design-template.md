# Software Architecture Document (SAD) – [Scope]

- **Document ID**: `SAD-NNN`
- **Version**: `0.1`
- **Status**: `DRAFT` | `IN_REVIEW` | `APPROVED`
- **Date**: `YYYY-MM-DD`
- **Owner**: `R04` (Solution Architect)

## 1. Architectural Drivers & Constraints
- Key FR/NFR, stack constraints, YAGNI boundaries.

## 2. System Context & Container Overview
- Liên kết Mermaid diagrams tại `docs/diagrams/architecture/`.

## 3. Layered Architecture & Module Boundaries
- Ánh xạ `frontend/` (HTML5/CSS3/Vanilla JS) và `src/object_scraper/` (`api`, `application`, `domain`, `infrastructure`, `workers`, `monitoring`, `config`, `common`) + 11 capabilities.
- Quy tắc import được phép / bị cấm.

## 4. Runtime, Concurrency & Recovery Design
- Thread model (FastAPI event loop vs Playwright owner thread + background worker), SQLAlchemy/SQLite WAL, WebSocket hub, cancellation, retry backoff, startup recovery.

## 5. Cross-Cutting Concerns
- Security (SSRF, XSS, SQLi, formula injection, secrets), Logging/Monitoring, Configuration.

## 6. Related ADRs & Risks
- Danh sách `ADR-NNNN` và rủi ro kiến trúc trong `RISK_REGISTER.md`.
