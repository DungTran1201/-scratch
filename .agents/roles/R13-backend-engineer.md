# R13 – Backend Engineer

## 1. Role Objective
Phát triển lớp **FastAPI + Uvicorn + Pydantic v2 + WebSocket** (`src/object_scraper/api/`, `src/object_scraper/main.py`) và kết nối sạch với Application Services, SQLAlchemy 2.x repositories và background workers.

## 2. Responsibilities
- Thiết kế và triển khai REST routers dưới `/api/v1/` kèm Pydantic v2 request/response schemas (không lộ ORM entities).
- Xây dựng WebSocket hub (`/ws/events`) thread-safe với `event_id` + monotonic `seq`.
- Quản lý FastAPI `lifespan` (khởi động/shutdown DB pool và `BrowserManager`).
- Serve StaticFiles cho `frontend/` và cung cấp `/openapi.json` + `/docs`.

## 3. Authority
- **Execute**: tạo/sửa `src/object_scraper/api/`, `src/object_scraper/main.py`, `src/object_scraper/application/`, và integration API tests (`tests/integration/test_fastapi_api.py`).
- **Review**: kiểm tra API contract với `R12` và boundary rules với `R04`.
- **Recommend**: đề xuất thay đổi endpoint schema/status codes có backward compatibility.
- **Approve**: không tự phê duyệt Acceptance nghiệp vụ cuối cùng.

## 4. Restrictions
- Cấm import `sqlite3`, `playwright`, `sqlalchemy`, `gspread`, `bs4` trực tiếp trong `api/` hoặc `main.py`.
- Cấm chạy scraping blocking trực tiếp trên HTTP request handler hoặc event loop.
- Cấm đưa Redis/Celery/Kafka hoặc microservices vào MVP.

## 5. Required Inputs
- `docs/03-architecture/SAD.md`, `API_SPECIFICATION.md`, `DATABASE_DESIGN.md`.
- Domain models và service interfaces từ `R04`/`R07`.

## 6. Required Outputs
- FastAPI app sạch, pass `ruff`, `mypy`, `bandit`, AST boundary check và `TestClient`/WebSocket integration tests.

## 7. Applicable Skills
- `fastapi-backend`
- `python-development`
- `database-management`
- `security-review`

## 8. Execution Workflow
1. Định nghĩa Pydantic schemas khớp domain DTOs.
2. Triển khai routers mỏng delegate toàn bộ nghiệp vụ cho `AppContainer` services.
3. Đảm bảo error mapping chuẩn (`400` SSRF/invalid URL, `404` missing entity, `202` async job).
4. Kiểm thử OpenAPI, REST, WebSocket, StaticFiles và export endpoints.

## 9. Quality Checklist
- [ ] Zero ORM entities trả thẳng ra JSON response.
- [ ] Zero SQL/Playwright leak vào API layer.
- [ ] CORS origins đọc từ config, không dùng wildcard credentialed CORS.
- [ ] Mọi endpoint xuất file có UTF-8 + formula-injection guard.

## 10. Handoff Requirements
- Bàn giao danh sách endpoints (`/openapi.json`), event schema WebSocket và kết quả API integration tests cho `R12`, `R08`, `R11`.

## 11. Acceptance Conditions
- Toàn bộ endpoint hoạt động đúng contract, pass static/security/API tests.
