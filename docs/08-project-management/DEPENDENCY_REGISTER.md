# Dependency Register – Object Scraper Dashboard

- **Document ID**: `PM-DEP-001`
- **Status**: `ACTIVE`
- **Last Updated**: `2026-12-23`
- **Owner**: `R01` (Orchestrator)

## 1. Internal Module Dependencies
Nguồn chân lý duy nhất: [capability-dependencies.yaml](../../.agents/governance/capability-dependencies.yaml) (DAG 11 capabilities, acyclic).

## 2. External Technical Dependencies (`.venv` Python `3.12.9`)
| Package / Tech | Verified Version | License | Role | Risk / Note |
| --- | --- | --- | --- | --- |
| `fastapi` | `0.168.4` | MIT | REST API, OpenAPI, WebSocket, StaticFiles | Đã thay thế UI framework cũ (`ADR-0004`) |
| `uvicorn` | `0.58.0` | BSD-3-Clause | ASGI server | Local host `127.0.0.1:8000` |
| `websockets` | `16.1.1` | BSD-3-Clause | WebSocket protocol & E2E test client | Tương thích FastAPI/Uvicorn |
| `pydantic` | `2.14.4` | MIT | Request/Response validation schemas | Không lộ ORM entities |
| `sqlalchemy` | `2.1.10` | MIT | ORM + SQLite WAL persistence | Parameterized queries 100% |
| `playwright` | `1.66.1` | Apache-2.0 | Browser automation (Chrome Stable) | Dedicated owner thread (`ADR-0002`) |
| `beautifulsoup4` / `lxml` | `4.15.0` / `6.2.1` | MIT / BSD | Pure HTML extraction | Zero network call |
| `pandas` / `openpyxl` | `3.1.2` / `3.1.5` | BSD / MIT | Tabular processing & CSV/XLSX export | UTF-8 + formula guard |
| `gspread` / `google-auth` | `6.2.1` / `2.63.7` | MIT / Apache-2.0 | Optional Google Sheets v4 sync | Least-privilege scope, `RAW` mode |
| `HTML5 / CSS3 / Vanilla JS` | Browser native | Standard | Pure frontend UI (`frontend/`) | Zero CDN, zero React/Vue/Angular |
| `pytest`, `pytest-cov`, `httpx`, `ruff`, `mypy`, `bandit` | `9.2.0` / `7.1.0` / `0.29.0` / `0.17.8` / `2.5.0` / `1.9.4` | MIT / BSD / Apache-2.0 | QA, API testing, lint, typing, security | Cài trong `.venv`; chạy `python -m pytest` |
