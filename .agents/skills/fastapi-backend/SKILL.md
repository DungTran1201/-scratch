---
name: fastapi-backend
description: Designs, builds, validates, and tests the FastAPI REST API, WebSocket event hub, Pydantic v2 schemas, SQLAlchemy ORM persistence, and background worker integration for Object Scraper Dashboard. Use whenever editing src/object_scraper/api/, main.py, schemas, or API tests.
metadata:
  version: "1.0"
  phase: "P03-P07"
  owner: "R13"
  source_basis: "custom-repo-skill"
---

# FastAPI Backend Development

## 1. Metadata & Description
- **Skill ID**: `fastapi-backend`
- **Primary Roles**: `R13` (Backend Engineer), phối hợp `R04` (Architect) & `R07` (Data Engineer)
- **Description**: Phát triển backend **Python 3.12 + FastAPI + Uvicorn + Pydantic v2 + SQLAlchemy + SQLite** cho **Object Scraper Dashboard**, tách biệt hoàn toàn REST/WebSocket API khỏi nghiệp vụ, database và browser automation.

## 2. Activation Conditions
- **Kích hoạt khi**: tạo/sửa `src/object_scraper/main.py`, `api/routes/`, `api/schemas/`, `api/dependencies/`, `api/websocket/`, hoặc tests HTTPX/FastAPI.
- **Không kích hoạt khi**: chỉnh thuần HTML/CSS/JS trong `frontend/` hoặc CSS styling.

## 3. Responsibilities
- Phơi bày REST API versioned `/api/v1/` và WebSocket `/ws/events` kèm OpenAPI docs tự động.
- Xác thực toàn bộ request/response bằng Pydantic v2 — không bao giờ trả ORM entity trực tiếp.
- Giữ `main.py` mỏng (chỉ wiring `lifespan`, routers, CORS, `StaticFiles`).

## 4. Inputs
- `docs/03-architecture/API_SPECIFICATION.md`, `SAD.md`, `ADR-0004`.
- Application service facades (`application/services/`).

## 5. Execution Steps
1. Tổ chức routers theo domain: `system`, `browser`, `scraping`, `products`, `dashboard`, `exports`, `google_sheets`.
2. Dùng `Depends(get_container)` từ `api/dependencies/`; không đặt SQL hay Playwright trực tiếp trong route handler.
3. Trả HTTP status chính xác (`200`, `201`, `202`, `400`, `404`, `409`, `422`, `502`/`503`) và lỗi JSON nhất quán.
4. Truyền realtime events (`scraping.job.*`, `browser.status.changed`, `system.notification`) qua `WebSocketHub` thread-safe có `seq` & `event_id` (SQLite vẫn là source of truth).
5. Giới hạn CORS về origin cục bộ; phục vụ `frontend/` qua `StaticFiles`.
6. Viết tests bằng `fastapi.testclient.TestClient` / `httpx`.

## 6. Outputs
- `src/object_scraper/main.py`, `api/{routes,schemas,dependencies,websocket}/`.
- API contract & integration tests (`tests/integration/`).

## 7. Constraints
- Cấm đưa Streamlit trở lại repository.
- Cấm chạy scraping blocking trực tiếp bên trong request HTTP.
- Cấm trả SQLAlchemy ORM object trực tiếp hoặc rò rỉ stacktrace/secrets ra JSON error.

## 8. Quality Checklist
- [ ] OpenAPI `/openapi.json` và `/docs` hoạt động không lỗi.
- [ ] Mọi route có Pydantic schema & error handling chuẩn.
- [ ] Scraping chạy bất đồng bộ ở background worker, API không bị block.
- [ ] WebSocket broadcast thread-safe kèm `seq` + `event_id`.
- [ ] Pass `ruff`, `mypy`, `bandit`, `python -m pytest`.

## 9. Reference Materials
- [FastAPI Official Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy 2.x Docs](https://docs.sqlalchemy.org/)
- [Pydantic v2 Docs](https://docs.pydantic.dev/)
