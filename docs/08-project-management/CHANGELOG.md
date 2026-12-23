# Changelog – Object Scraper Dashboard

Theo định dạng [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] – FastAPI + Pure HTML5/CSS3/Vanilla JS Migration (`2026-12-23`)
### Added
- Backend FastAPI (`src/object_scraper/main.py`, `api/routes/`, `api/schemas/`, `api/dependencies/`, `api/websocket/hub.py`) phục vụ `/api/v1/*`, `/ws/events`, `/openapi.json`, `/docs`, và `StaticFiles` cho `frontend/`.
- Frontend thuần **HTML5 + CSS3 + Vanilla JavaScript** (`frontend/index.html`, 6 pages trong `frontend/pages/`, CSS Light/Dark responsive, centralized `api-client.js`, `ws-client.js` với reconnect + `event_id`/`seq` + fallback 3s, safe DOM helpers `ui.js`, offline Canvas chart).
- SQLAlchemy 2.x ORM (`infrastructure/database/orm_models.py`, `connection.py`, `repositories.py`) trên SQLite WAL (`foreign_keys = ON`, `busy_timeout = 5000`).
- Cached non-blocking `BrowserHealth` snapshot trong `BrowserManager` (ngăn deadlock khi dashboard poll `/api/v1/browser/status` trong lúc owner thread bận điều hướng).
- 3 roles mới (`R12` Frontend Engineer, `R13` Backend Engineer, `R14` Browser Automation Engineer), 2 skills mới (`fastapi-backend`, `frontend-html`), `ADR-0004`, `API_SPECIFICATION.md`, `FRONTEND_SPECIFICATION.md`, `tests/integration/test_fastapi_api.py`, nâng cấp `tests/e2e/test_e2e_browser_001.py`.

### Removed
- Gỡ bỏ hoàn toàn Streamlit khỏi `.venv`, `requirements.txt`, `pyproject.toml`, `src/object_scraper/presentation/`, `.streamlit/`, `tests/integration/test_ui_apptest.py`, và các tham chiếu hoạt động trong governance/docs/diagrams.

## [Unreleased] – Project Engineering Framework (`2026-12-23`)
### Added
- Cấu trúc repository hoàn chỉnh: `src/object_scraper/` (8 layered boundary packages, zero business logic), `tests/`, `config/`, `scripts/`, `data/samples/`, `logs/`, `pyproject.toml`, `requirements.txt`, `.env.example`.
- Hệ thống Agent Governance trong `.agents/`: `roles/` (11 roles `R01`–`R11`), `policies/` (10 mandatory policies), `templates/` (12 reusable templates), `governance/` (7 YAML files), `workflows/` (6 lifecycle YAML files).
- Hai skill mới: `diagram-engineering`, `project-management`.
- Bộ tài liệu nền tảng `docs/00-project-foundation/` .. `docs/08-project-management/` và 5 biểu đồ Mermaid trong `docs/diagrams/`.
- Báo cáo Pilot Workflow (`Scraping Job Management`) tại `docs/08-project-management/FRAMEWORK_PILOT_REPORT.md`.

### Changed
- Chuẩn hóa và nâng cấp 12 skills hiện hữu lên đủ 10 trường chuẩn (tổng `14` skills, zero duplicate).
- Di chuyển nguồn chuẩn `artifact-matrix.yaml` và `capability-dependencies.yaml` từ `.agents/workflows/` sang `.agents/governance/`.
- Cập nhật `.gitignore` (chặn DB SQLite, credentials, cookies, runtime logs/data), `README.md`, và `AGENTS.md` (20 mục điều phối).
