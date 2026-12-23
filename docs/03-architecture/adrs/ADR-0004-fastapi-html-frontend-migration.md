# ADR-0004: Replace Streamlit with Pure HTML5/CSS3/Vanilla JS Frontend & FastAPI Backend

- **ADR ID**: `ADR-0004`
- **Status**: `ACCEPTED` *(Chỉ thị kiến trúc chính thức của R02 – Người dùng)*
- **Date**: `2026-12-23`
- **Owner**: `R04` (Solution Architect) | **Approver**: `R02` (Product Owner)
- **Supersedes**: Phần UI Streamlit trong `ADR-0002` và `SAD-MVP-001`

## 1. Context
Phiên bản trước sử dụng Streamlit cho cả giao diện và luồng điều khiển. Người dùng (`R02`) đã phê duyệt thay đổi công nghệ bắt buộc:
- **Frontend**: **HTML5 + CSS3 + Vanilla JavaScript** (Fetch API + WebSocket API; không dùng React/Vue/Angular/Next.js).
- **Backend**: **Python 3.12 + FastAPI + Uvicorn + Pydantic + SQLAlchemy + SQLite**.

## 2. Decision
1. Gỡ bỏ hoàn toàn `streamlit`, `src/object_scraper/presentation/`, `.streamlit/`, và `test_ui_apptest.py`. Không giữ hai kiến trúc UI song song.
2. Triển khai `src/object_scraper/main.py` + `src/object_scraper/api/` (`routes/`, `schemas/`, `dependencies/`, `websocket/`) phục vụ REST `/api/v1/`, WebSocket `/ws/events`, OpenAPI `/docs`, và static assets `frontend/` qua `StaticFiles`.
3. Nâng cấp tầng persistence `infrastructure/database/` sang **SQLAlchemy 2.x ORM** trên **SQLite WAL** (giữ nguyên 8 entities + `schema_migrations`), luôn map sang domain dataclasses / Pydantic DTO trước khi trả về Frontend.
4. Giữ nguyên kiến trúc **dedicated single-owner browser command thread** (`BrowserManager`, `ADR-0001`/`ADR-0002`) cho **Google Chrome Stable** thật + persistent profile cô lập `%LOCALAPPDATA%\ObjectScraper\BrowserProfile`.
5. Xây dựng `frontend/` thuần HTML5/CSS3/Vanilla JS với `api-client.js` tập trung, `ws-client.js` có reconnect/dedup/fallback polling, Dark/Light theme, và safe DOM rendering (zero `innerHTML` với dữ liệu scraped).

## 3. Alternatives Considered
| Option | Pros | Cons | Rejection Rationale |
| --- | --- | --- | --- |
| Giữ Streamlit song song | Tận dụng code UI cũ | Hai kiến trúc UI trùng lặp, xung đột baseline | Bị cấm theo chỉ thị R02 |
| React / Vue SPA | Ecosystem lớn | Phải thêm Node/bundler/build step & abstraction thừa | Người dùng yêu cầu HTML thuần |

## 4. Consequences
- **Positive**: Phân tách Frontend/Backend rành mạch, REST + OpenAPI chuẩn hóa, WebSocket realtime mượt hơn polling rerun, kiểm thử API dễ dàng bằng HTTPX.
- **Negative / Trade-offs**: Cần tự viết DOM helpers, validation phía client, theme CSS và WebSocket reconnect client (đã giữ tối giản, không framework).

## 5. Follow-up Actions
Cập nhật `AGENTS.md`, `pyproject.toml`, `requirements*.txt`, `.agents/**`, `docs/01..08/`, `docs/diagrams/`, gỡ package `streamlit` khỏi `.venv` và cài `fastapi`/`uvicorn`/`websockets`/`pydantic`/`sqlalchemy`/`httpx`.
