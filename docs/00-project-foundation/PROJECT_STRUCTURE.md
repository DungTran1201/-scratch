# Project Structure Specification

- **Phase**: P01 – Project Structure Engineering
- **Owner**: R04 – Solution Architect / R01 – Orchestrator
- **Last Updated**: 2026-12-23

## 1. Mục tiêu thiết kế

- Tách biệt rõ **Agent Governance** (`.agents/`), **Tài liệu sản phẩm & quản lý dự án** (`docs/`), **Mã nguồn phân lớp** (`src/object_scraper/`), **Kiểm thử** (`tests/`), và **Dữ liệu runtime** (`data/`, `logs/`).
- Tách biệt rạch ròi **Testing** (`docs/05-testing/`) với **Acceptance** (`docs/06-acceptance/`).
- Không trộn secrets, database SQLite, log runtime hoặc export vào Git.
- Không tạo file rỗng hoặc tầng thư mục thừa không có trách nhiệm rõ ràng.

## 2. Cây thư mục chính thức & trách nhiệm

| Đường dẫn | Trách nhiệm chính | Quy tắc biên |
| --- | --- | --- |
| `AGENTS.md` | Điều phối gốc cho AI coding agents (20 mục ngắn gọn) | Chỉ điều phối & liên kết; không nhúng toàn văn skills/policies |
| `README.md` | Tổng quan dự án, cấu trúc thực tế và hướng dẫn bắt đầu | Đồng bộ với cấu trúc thật |
| `pyproject.toml`, `requirements.txt` | Metadata package, dependencies, cấu hình `ruff`, `mypy`, `pytest` | Chỉ chứa thư viện trong stack được duyệt |
| `.env.example`, `.gitignore` | Mẫu env an toàn; chặn secret, DB, log, runtime data | Không chứa giá trị nhạy cảm thật |
| `.agents/roles/` | 14 định nghĩa vai trò (R01–R14) | Theo chuẩn 11 mục; không tự cấp quyền duyệt cuối |
| `.agents/skills/` | 15 skills chuẩn `agentskills.io` | Nạp chọn lọc (progressive disclosure) |
| `.agents/policies/` | 10 chính sách bắt buộc | Phải cụ thể, kiểm tra được |
| `.agents/templates/` | 12 mẫu tài liệu tái sử dụng | Chuẩn hóa metadata & cấu trúc |
| `.agents/governance/` | 7 YAML quản trị trung tâm (permissions, artifact matrix, DAG, gates, traceability, registry, project lifecycle) | Nguồn chân lý duy nhất cho governance |
| `.agents/workflows/` | 6 YAML vòng đời (development, docs, testing, acceptance, PM, release) | Mọi phase có Entry/Exit/Gate/Failure handling |
| `.agents/references/` | Nguồn chính thức, chuẩn kỹ thuật, upstream docs ghim SHA | Không chứa mã thực thi bên ngoài |
| `docs/00-project-foundation/` | Khảo sát, cấu trúc, brief, overview, scope, stakeholders, glossary, constraints, final report | Nền tảng dự án |
| `docs/01-requirements/` | SRS, FR/NFR, User Stories, Use Cases, Acceptance Criteria | Do R03 (BA) phụ trách; R02 duyệt |
| `docs/02-analysis/` | Phân tích quy trình nghiệp vụ, data flow, business rules | Đầu vào trực tiếp cho kiến trúc |
| `docs/03-architecture/` | SAD, Database Design, Data Dictionary, Interface Specs, `adrs/` | Do R04 (Architect) / R07 (Data) phụ trách |
| `docs/04-design/` | Component Specs, UI/UX Specs, User Flow, Navigation | Do R05 (UI/UX) / R04 phụ trách |
| `docs/diagrams/` | Biểu đồ Mermaid chia 5 nhóm: `business/`, `architecture/`, `database/`, `sequence/`, `workflows/` | Diagram-as-code, kiểm tra cú pháp |
| `docs/05-testing/` | Test Strategy, Test Plan, Test Cases, Test Data, Test/Defect Reports | Độc lập với Acceptance |
| `docs/06-acceptance/` | Acceptance Plan, Checklist, Requirement Traceability Matrix, Acceptance Reports | Evidence-based; tách biệt Engineer |
| `docs/07-deployment/` | Deployment Guide, Configuration Guide, User Guide, Runbook | Khớp mã nguồn thực tế & PowerShell 5.1 |
| `docs/08-project-management/` | Status, Roadmap, Backlog, Milestones, Task Tracking, Risk/Issue/Decision/Dependency Registers, Changelog, `PROGRESS_REPORTS/`, Pilot Report | Quản lý tiến độ & thay đổi |
| `docs/agent-foundation/` | Snapshot lịch sử phiên dựng Agent Foundation ban đầu | Giữ nguyên, không xóa, không copy trùng |
| `frontend/` | **HTML5 + CSS3 + Vanilla JS** thuần (6 trang, CSS tokens, `api-client.js`, `ws-client.js`, `ui.js`, `app.js`) | Zero framework/CDN/DOM XSS |
| `src/object_scraper/` | Package Backend **Modular Monolith + Layered** (`main.py`, `api/`, `application/`, `domain/`, `infrastructure/`, `workers/`, `monitoring/`, `config/`, `common/`) | Xem bảng ranh giới lớp bên dưới |
| `tests/` | `unit/`, `integration/`, `contract/`, `e2e/`, `fixtures/`, `conftest.py` | Unit tests 100% offline |
| `config/`, `scripts/`, `data/samples/`, `logs/` | Cấu hình không nhạy cảm, script tiện ích, sample đã sanitize, log runtime (gitignored) | Không lưu secrets/runtime DB |

## 3. Ánh xạ 11 Capabilities → `frontend/` + Backend Layered Subpackages

| Thành phần / Subpackage | Tầng kiến trúc | Capabilities tương ứng (`capability-dependencies.yaml`) | Ranh giới import |
| --- | --- | --- | --- |
| `frontend/` | Frontend UI | Dashboard (HTML5/CSS3/Vanilla JS) | Chỉ gọi `/api/v1` REST & `/ws/events` WS |
| `api/` + `main.py` | FastAPI Layer | REST routers, Pydantic schemas, WebSocketHub, StaticFiles | Không import `sqlalchemy`, `sqlite3`, `playwright`, `gspread`, `bs4` |
| `application/` | Application | Product Catalog facade, Scraping Job orchestration, Export/Sync use cases | Không import `fastapi` |
| `domain/` | Domain | Entities, Value Objects, Data Processing rules, Job state machine | Pure Python + `common` only (zero I/O) |
| `infrastructure/` | Infrastructure | SQLAlchemy/SQLite Persistence, Browser Automation, HTML Extraction, CSV/XLSX Export, Google Sheets Sync | Nơi duy nhất chứa SQLAlchemy ORM & adapter ngoài; không import `fastapi` |
| `workers/` | Worker | Scraping Manager worker thread, retry/cancel/rate limit | Chạy `playwright.sync_api` ngoài FastAPI event loop; không import `fastapi` |
| `monitoring/` | Monitoring | Logging and Monitoring (structured log, redaction, metrics) | Không import `fastapi`, `playwright`, `gspread` |
| `config/` | Cross-cutting Config | Configuration Management | Chỉ import stdlib, `common`, `pyyaml` |
| `common/` | Cross-cutting Common | Error taxonomy, URL/SSRF validator, spreadsheet sanitizer, hash/time | Stdlib only |

## 4. Quy tắc duy trì cấu trúc

- Mọi thay đổi cấu trúc thư mục cấp 1 hoặc thêm subpackage mới phải cập nhật file này, `README.md`, `capability-dependencies.yaml`, và được ghi ADR nếu ảnh hưởng ranh giới kiến trúc.
- Không đặt logic nghiệp vụ trong `scripts/` hoặc `presentation/`.
- Dữ liệu mẫu trong `data/samples/` và `tests/fixtures/` phải được sanitize trước khi lưu.
