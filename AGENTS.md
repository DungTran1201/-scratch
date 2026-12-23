# AGENTS.md – Object Scraper Dashboard

Bộ điều phối quản trị trung tâm cho mọi AI coding agent làm việc trong repository này. **Đọc file này trước khi thực hiện bất kỳ nhiệm vụ nào.** Chi tiết nằm trong `.agents/` và `docs/` — chỉ nạp tài liệu khớp tác vụ (progressive disclosure).

> **Quyết định kiến trúc mới nhất (`ADR-0004`)**: **Streamlit đã bị gỡ bỏ hoàn toàn**. Hệ thống bắt buộc dùng **Frontend HTML5 + CSS3 + Vanilla JavaScript** và **Backend Python 3.12 + FastAPI + Uvicorn + Pydantic + SQLAlchemy + SQLite**. Cấm cài lại Streamlit hoặc thêm React/Vue/Angular/Next.js.

## 1. Project Overview
**Object Scraper Dashboard** là ứng dụng web tách biệt Frontend/Backend giúp tự khởi chạy **Google Chrome Stable** với persistent automation profile cô lập, nhận URL, trích xuất HTML/ảnh/thuộc tính bằng Playwright + BeautifulSoup4 + lxml, lưu trữ qua SQLAlchemy/SQLite, quản lý Product Catalog, theo dõi tiến trình scraping thời gian thực qua REST + WebSocket, xuất CSV/XLSX và đồng bộ Google Sheets độc lập.

## 2. Project Scope
- **In-Scope**: Browser Profile Management (Chrome Stable thật + `%LOCALAPPDATA%\ObjectScraper\BrowserProfile`), URL input & SSRF guard, Playwright scraping, BS4 extraction, SQLAlchemy/SQLite persistence, Product Catalog, Dashboard realtime (WebSocket + polling fallback), Scraping Jobs/Logs/Cancel/Retry, CSV/XLSX export, Google Sheets sync độc lập.
- **Out-of-Scope**: Streamlit, React/Vue/Angular/Next.js, Microservices, Celery/Redis/Kafka, Vector DB, RAG, Multi-Agent runtime, AI Vision Pipeline phức tạp, distributed scraping, hoặc bất kỳ cơ chế vượt CAPTCHA/access control hay chạm profile Chrome cá nhân.

## 3. Repository Structure
`frontend/` (HTML5/CSS3/Vanilla JS static assets), `src/object_scraper/` (`main.py`, `api/`, `application/`, `domain/`, `infrastructure/`, `workers/`, `monitoring/`, `config/`, `common/`), `tests/` (`unit/`, `integration/`, `contract/`, `e2e/`, `fixtures/`), `.agents/` (`roles/`, `skills/`, `policies/`, `templates/`, `governance/`, `workflows/`, `references/`), `docs/00..08/` + `docs/diagrams/`, `config/`, `scripts/`, `data/samples/`, `logs/`.

## 4. Technology Constraints
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (Fetch API, WebSocket API, offline SVG/Canvas charts — zero CDN dependency bắt buộc).
- **Backend**: Python `3.12` (`.venv`), FastAPI, Uvicorn, WebSockets, Pydantic v2, SQLAlchemy 2.x, SQLite (`stdlib`, WAL mode), Playwright (`playwright.sync_api`), BeautifulSoup4, `lxml`, Pandas `3.x`, OpenPyXL, `gspread` + `google-auth`.
- **QA & Tooling**: `pytest` (**luôn dùng `python -m pytest` trong `.venv`**, cấm `pytest.exe` Python 3.8 toàn cục), `httpx`, `ruff`, `mypy`, `bandit`, Mermaid, YAML/TOML.

## 5. Architecture Principles
**Modular Monolith + Layered Architecture + Frontend/Backend Separation** (`ADR-0001`..`ADR-0004`):
- `frontend/` chỉ giao tiếp với Backend qua REST (`/api/v1/`) và WebSocket (`/ws/events`); **cấm** truy cập DB, browser, file persistence hoặc Google Sheets trực tiếp.
- `api/` chỉ validate Pydantic schemas, gọi `application/services/` và phát sự kiện WebSocket; **cấm** đặt browser automation hay SQL trong route handlers hoặc `main.py`.
- `domain/` & HTML parser cấm network/disk I/O; toàn bộ ORM/SQL nằm trong `infrastructure/database/`.
- `BrowserManager` sở hữu **một** background command thread duy nhất chạy `playwright.sync_api` với **Google Chrome Stable** thật + persistent profile cô lập.
- SQLite bật `WAL`, `foreign_keys = ON`, `busy_timeout = 5000` (qua SQLAlchemy `connect` event).

## 6. Agent Role System
Hệ thống vai trò tại [.agents/roles/README.md](.agents/roles/README.md) (`R01`–`R14`: Orchestrator, Product Owner, BA, Architect, UI/UX, Software/Frontend/Backend/Browser Automation Engineers, Data Engineer, QA, Security, Technical Writer, Acceptance Reviewer) và ma trận quyền tại [role-permissions.yaml](.agents/governance/role-permissions.yaml). Trong môi trường **single-agent**, Agent chuyển vai tuần tự theo phase và ghi tách biệt trách nhiệm. **Người dùng giữ quyền `R02` (Product Owner) phê duyệt cuối cùng.**

## 7. Skill Activation Rules
Chỉ nạp `SKILL.md` tối thiểu khớp tác vụ (`15` skills trong `.agents/skills/`):

| Skill | Đường dẫn | Kích hoạt |
| --- | --- | --- |
| `project-discovery` | `.agents/skills/project-discovery/SKILL.md` | P00 / khảo sát repo & môi trường |
| `requirements-engineering` | `.agents/skills/requirements-engineering/SKILL.md` | P01 / SRS, UC, US, AC |
| `architecture-design` | `.agents/skills/architecture-design/SKILL.md` | P02–P03 / SAD, boundaries, ADRs |
| `diagram-engineering` | `.agents/skills/diagram-engineering/SKILL.md` | Biểu đồ Mermaid |
| `python-development` | `.agents/skills/python-development/SKILL.md` | Code Python, config, logging |
| `fastapi-backend` | `.agents/skills/fastapi-backend/SKILL.md` | FastAPI routes, Pydantic, WebSocket, `main.py` |
| `frontend-html` | `.agents/skills/frontend-html/SKILL.md` | HTML5, CSS3, Vanilla JS, API/WS clients |
| `web-scraping` | `.agents/skills/web-scraping/SKILL.md` | Chrome Stable, Playwright, BS4, workers |
| `database-management` | `.agents/skills/database-management/SKILL.md` | SQLAlchemy ORM, SQLite WAL, schema |
| `data-export` | `.agents/skills/data-export/SKILL.md` | CSV/XLSX export (`openpyxl`/`pandas`) |
| `google-sheets-integration` | `.agents/skills/google-sheets-integration/SKILL.md` | `gspread`, auth, batch sync, backoff |
| `testing-quality` | `.agents/skills/testing-quality/SKILL.md` | Pytest, HTTPX, E2E, defects |
| `security-review` | `.agents/skills/security-review/SKILL.md` | SSRF, XSS, SQLi, secrets, formula injection |
| `project-management` | `.agents/skills/project-management/SKILL.md` | Status, tasks, risks, CR |
| `technical-documentation` | `.agents/skills/technical-documentation/SKILL.md` | README, API/Deployment/Runbook guides |

## 8. Documentation Rules
Tuân thủ [documentation-standards.md](.agents/policies/documentation-standards.md), [artifact-matrix.yaml](.agents/governance/artifact-matrix.yaml), và [documentation-lifecycle.yaml](.agents/workflows/documentation-lifecycle.yaml).

## 9. Diagram Rules
Sử dụng **Mermaid** theo [diagram-standards.md](.agents/policies/diagram-standards.md) dưới `docs/diagrams/`.

## 10. Development Lifecycle
Thực hiện tuần tự theo [development-lifecycle.yaml](.agents/workflows/development-lifecycle.yaml) (`P00`–`P09` cho MVP V0.1: Discovery → Requirements → Architecture → Frontend/API Design → Backend → Frontend → Integration → Testing → Acceptance → Docs/Release). Ưu tiên Vertical Slice end-to-end trước khi mở rộng.

## 11. Coding Standards
Tuân thủ [coding-standards.md](.agents/policies/coding-standards.md) (`ruff`, `mypy`, `bandit`, Python `>=3.11`, UTF-8/`pathlib.Path`, zero ORM leaks to Frontend, zero `innerHTML` with untrusted scraped data).

## 12. Testing Lifecycle
Testing (`R08`) độc lập với Acceptance theo [testing-lifecycle.yaml](.agents/workflows/testing-lifecycle.yaml) và [testing-standards.md](.agents/policies/testing-standards.md): Pytest, HTTPX (`TestClient`), offline HTML fixtures, temporary SQLite, controlled local HTTP server cho E2E trên Chrome Stable thật.

## 13. Acceptance Lifecycle
Nghiệm thu evidence-based `4` cấp theo [acceptance-lifecycle.yaml](.agents/workflows/acceptance-lifecycle.yaml) và [acceptance-standards.md](.agents/policies/acceptance-standards.md). **Cấm đồng nhất `Implementation Completed` với `ACCEPTED`**. Chỉ **`R02` (Người dùng)** phê duyệt cuối và `WAIVED`.

## 14. Project Management Rules
Quản trị tiến độ, tasks, milestones, rủi ro, issues, decisions và CR tại `docs/08-project-management/` theo [project-management-standards.md](.agents/policies/project-management-standards.md).

## 15. Git Rules
Tuân thủ [git-standards.md](.agents/policies/git-standards.md): không tự ý `git commit`/`git push`; cấm lệnh phá hủy thay đổi chưa commit; kiểm tra `git status -s` trước khi bàn giao.

## 16. Security Rules
Tuân thủ [security-standards.md](.agents/policies/security-standards.md): SSRF guard (cả redirect), zero DOM XSS (`textContent`), SQLAlchemy parameterized queries, formula injection guard (`RAW` Sheets / `'` CSV/XLSX), secret redaction, không commit credentials/DB/logs/profile, cấm bypass CAPTCHA.

## 17. DoR (Definition of Ready)
Task chỉ chuyển sang `READY`/`IN_PROGRESS` khi đủ: Task ID, Requirement ID, mục tiêu rõ, I/O, AC, module ảnh hưởng, dependencies, và đã chốt câu hỏi mở.

## 18. DoD (Definition of Done)
Code đạt `ruff`/`mypy`/`bandit`, tests liên quan đã chạy & lưu bằng chứng, `0` lỗi nghiêm trọng mở, tài liệu/biểu đồ đồng bộ, liên kết Req ID ↔ AC ↔ Evidence (**chưa** tự đồng nghĩa Acceptance Approved).

## 19. Quality Gates
Kiểm soát tại `QG-00`..`QG-07` trong [quality-gates.yaml](.agents/governance/quality-gates.yaml). Cấm gộp `QG-06` (Testing/Security) với `QG-07` (Acceptance/Release).

## 20. Traceability Rules
Duy trì chuỗi `Requirement → Design → Component → API/Source Code → Test Case → Acceptance Criteria` tại [REQUIREMENT_TRACEABILITY_MATRIX.md](docs/06-acceptance/REQUIREMENT_TRACEABILITY_MATRIX.md).

**Thứ tự ưu tiên khi xung đột**: Quyết định phê duyệt bằng văn bản của `R02` (Người dùng) → `AGENTS.md` → `.agents/policies/*` & `.agents/governance/*` → `.agents/workflows/*` → `.agents/skills/*`.
