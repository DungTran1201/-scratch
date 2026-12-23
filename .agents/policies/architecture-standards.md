# Architecture Standards Policy

- **Policy ID**: `POL-ARCH-001`
- **Status**: `MANDATORY`
- **Applies To**: `src/object_scraper/**`, `docs/03-architecture/**`, `.agents/governance/capability-dependencies.yaml`

## Rules

1. **Approved Architecture Style**: Giữ **Modular Monolith + Layered Architecture + Frontend/Backend Separation** (`frontend/` HTML5/CSS3/Vanilla JS + `src/object_scraper/` gồm `api`, `application`, `domain`, `infrastructure`, `workers`, `monitoring`, `config`, `common`).
2. **Strict Unidirectional Import Boundaries**:
   - `frontend/`: HTML5 + CSS3 + Vanilla JS thuần; chỉ gọi Backend qua `/api/v1` REST và `/ws/events` WebSocket (zero SQL/Playwright/Sheets, zero React/Vue/Angular/Next.js/Streamlit).
   - `common`: chỉ import Python stdlib.
   - `config`: chỉ import stdlib, `common`, `pyyaml`.
   - `monitoring`: chỉ import stdlib, `config`, `common`.
   - `domain`: pure Python + `common` (**cấm** network, disk I/O, `fastapi`, `sqlalchemy`, `sqlite3`, `playwright`, `pandas`, `gspread`).
   - `infrastructure`: nơi **duy nhất** chứa SQLAlchemy ORM/SQLite persistence và adapter thư viện ngoài (`sqlalchemy`, `sqlite3`, `playwright`, `bs4`, `pandas`, `openpyxl`, `gspread`, `google-auth`); **cấm** import `fastapi`.
   - `workers`: điều phối `playwright.sync_api` và retry/cancel trên worker thread nền; **cấm** import `fastapi`.
   - `application`: điều phối use cases và DTO/protocols; **cấm** import `fastapi`.
   - `api` & `main.py`: chỉ gọi `application` / `config` / `common` / `domain` DTOs / Pydantic schemas; **cấm** import `sqlite3`, `playwright`, `sqlalchemy`, `gspread`, `bs4`.
3. **Acyclic Dependencies**: Đồ thị 11 capabilities trong `capability-dependencies.yaml` **phải** luôn là DAG không chu trình.
4. **Pure Extraction**: HTML parser trong `infrastructure` (hoặc module tách riêng) phải là pure function trên `(html, base_url)` — zero network call.
5. **Concurrency & Recovery**:
   - SQLite file DB bật `WAL mode`, `foreign_keys = ON`, `busy_timeout = 5000`; mở connection per-operation/per-thread.
   - Cấm giữ transaction SQLite mở khi gọi Playwright/HTTP/Google Sheets API.
   - Mọi job bị kẹt ở `running` khi ứng dụng khởi động lại phải được chuyển sang `interrupted` để người dùng quyết định retry.
6. **Stack Discipline & ADRs**: Cấm tự ý thêm Microservices, Celery/Redis/Kafka, Vector DB, RAG, Multi-Agent Infrastructure hoặc AI Vision Pipeline. Mọi quyết định kiến trúc có trade-off lớn **phải** có ADR tại `docs/03-architecture/adrs/`.
