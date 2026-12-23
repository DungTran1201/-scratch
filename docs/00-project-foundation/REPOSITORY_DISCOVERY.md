# Repository Discovery Report – Project Engineering Framework

- **Phase**: P00 – Repository Discovery
- **Date**: 2026-12-23
- **Repository Path**: `c:\Users\PC\Project\scratch`
- **Remote**: `origin` → `https://github.com/DungTran1201/-scratch.git`
- **Branch / Base Commit**: `main` @ `66eca91` (`Initial commit`)
- **Working Tree Status**: Untracked additions từ phiên Agent Foundation trước đó: `AGENTS.md`, `.agents/`, `docs/agent-foundation/`; không có thay đổi lên file tracked (`README.md`, `.gitignore`).

## 1. Existing Structure

| Path | Count | Mô tả hiện trạng |
| --- | --- | --- |
| `.gitignore` | 1 | Template Python chuẩn GitHub (223 dòng), chưa chặn `*.db`, `*.sqlite*`, `*-wal`/`*-shm`, `credentials*.json`, `service-account*.json`, `token*.json`, `client_secret*.json`, `data/` runtime, `logs/`, `exports/` |
| `README.md` | 1 | 10 bytes, chỉ chứa `# -scratch` |
| `AGENTS.md` | 1 | Bộ điều phối Agent Foundation gốc (15 mục) |
| `.agents/README.md` | 1 | Hướng dẫn cấu trúc `.agents/` |
| `.agents/skills/` | 12 | `database-management`, `data-export`, `documentation`, `google-sheets-integration`, `project-discovery`, `python-development`, `requirements-engineering`, `security-compliance`, `software-architecture`, `streamlit-dashboard`, `testing-quality`, `web-scraping` |
| `.agents/workflows/` | 3 | `development-lifecycle.yaml`, `capability-dependencies.yaml`, `artifact-matrix.yaml` |
| `.agents/references/` | 20 | `official-sources.md`, `technical-standards.md`, và `upstream/` (18 file `.md`/`LICENSE` ghim SHA, Apache-2.0/MIT) |
| `docs/agent-foundation/` | 3 | `REPOSITORY_DISCOVERY.md`, `SKILL_RESEARCH.md`, `AGENT_FOUNDATION_REPORT.md` |

Không có mã nguồn ứng dụng (`src/`), tests (`tests/`), `pyproject.toml`, `requirements.txt`, `.env.example`, `config/`, `scripts/`, `data/`, hay `logs/`.

## 2. Existing Technologies & Host Environment

- **OS / Shell**: Windows, PowerShell 5.1.
- **Python**: `3.14.10` (mặc định trên PATH; chỉ có `sqlite3` stdlib). **Phát hiện rủi ro PATH**: lệnh `pytest.exe` trên PATH đang trỏ tới `C:\Users\PC\AppData\Local\Programs\Python\Python38\Scripts\pytest.exe` (Python 3.8 đã hết vòng đời). Mọi quy trình kiểm thử bắt buộc dùng `.venv` + `python -m pytest` (Python `>=3.11`).
- **Tooling khác**: `git 2.51.0.windows.2`, `gh 2.102.0`, `node v24.18.0`, `npx 11.16.0`; chưa có `mmdc` (Mermaid CLI), `ruff`, hay `mypy`.
- **Khả năng nạp Skill thực tế**: môi trường Antigravity **tự động phát hiện và nạp metadata** từ `.agents/skills/<name>/SKILL.md` và rule từ `AGENTS.md` (đã xác minh trực tiếp trong phiên làm việc). Lưu ý: không phải mọi công cụ Agent Coding khác đều tự nạp `.agents/skills/` — cần ghi rõ cảnh báo này trong `AGENTS.md`.
- **Technology direction mục tiêu**: Python (`>=3.11`), Streamlit (`1.69.0`), Playwright (`1.66.1`), BeautifulSoup4 (`4.15.0`), Pandas (`3.1.2`), SQLite (`stdlib`), OpenPyXL (`3.1.5`), Google Sheets API / `gspread` (`6.2.1`) + `google-auth` (`2.63.7`), Pytest (`9.2.0`), Mermaid, YAML/TOML.

## 3. Existing Architectural Decisions & Conventions

- **Modular monolith, YAGNI** (không tự ý thêm Microservices, Vector DB, RAG, Multi-Agent Infrastructure).
- **Đã định hình 11 modules chức năng** trong `capability-dependencies.yaml` (cần ánh xạ sang 6+2 tầng mục tiêu: `presentation/`, `application/`, `domain/`, `infrastructure/`, `workers/`, `monitoring/`, `config/`, `common/`).
- **Tách lớp nghiêm ngặt**: UI không gọi SQLite/Playwright trực tiếp; parser HTML thuần hàm (zero network); SQLite WAL + FK + busy_timeout; `playwright.sync_api` chạy trên worker riêng; Google Sheets batch upsert idempotent.
- **Ngôn ngữ**: identifier/code/YAML key/path bằng tiếng Anh; tài liệu nghiệp vụ/báo cáo bằng tiếng Việt nhất quán.
- **Chuẩn Skill**: `agentskills.io` (YAML frontmatter `name`/`description`/`metadata`).

## 4. Duplicates, Conflicts & Gaps Detected

| Vấn đề phát hiện | Loại | Đánh giá tác động |
| --- | --- | --- |
| Thiếu `.agents/roles/`, `.agents/policies/`, `.agents/templates/`, `.agents/governance/` | Gap | Chưa có hệ vai trò R01–R11, ma trận quyền Execute/Review/Recommend/Approve, policy bắt buộc, template tái sử dụng và Quality Gates trung tâm |
| `artifact-matrix.yaml` và `capability-dependencies.yaml` đang nằm ở `.agents/workflows/` | Placement mismatch | Cần chuyển nguồn chuẩn sang `.agents/governance/` và xóa bản cũ sau khi cập nhật mọi liên kết để tránh trùng lặp nguồn chân lý |
| Tên 4 skill lệch chuẩn mới: `software-architecture`, `streamlit-dashboard`, `security-compliance`, `documentation`; thiếu 2 skill: `diagram-engineering`, `project-management` | Naming / Gap | Đổi tên chuẩn hóa sang `architecture-design`, `streamlit-development`, `security-review`, `technical-documentation`; giữ thêm `data-export` (giá trị cao cho CSV/XLSX/pandas 3.x); tổng `14` skills |
| Kiến trúc tài liệu cũ (`docs/agent-foundation/`) chưa tách 9 nhóm (`00`..`08` + `diagrams/`) | Structure gap | Giữ nguyên `docs/agent-foundation/` làm snapshot lịch sử (không xóa, không nhân đôi nội dung) và đặt toàn bộ tài liệu chính thức mới tại `docs/00-project-foundation/` .. `docs/08-project-management/` |
| Chưa có tách biệt Testing (`05-testing/`) vs Acceptance (`06-acceptance/`) và chưa có hệ thống PM (`08-project-management/`) | Governance gap | Cần xây độc lập hai lifecycle + tài liệu PM (roadmap, backlog, milestones, tasks, risks, issues, decisions, changelog, dependencies) |
| Chưa có `pyproject.toml`, `requirements.txt`, `.env.example`, `src/`, `tests/`, `config/`, `scripts/`, `data/samples/`, `logs/` | Structure gap | Cần tạo khung thư mục và file cấu hình chuẩn (không triển khai business logic) |
| `.gitignore` thiếu rule bảo mật cho DB/credentials/runtime logs/data | Security gap | Cần bổ sung section riêng cuối `.gitignore` (giữ nguyên 223 dòng gốc) |
| `AGENTS.md` hiện có 15 mục, chưa bao phủ Role System, Diagram/Docs/PM/Acceptance/Traceability/Quality Gates riêng | Orchestration gap | Cần nâng cấp `AGENTS.md` lên 20 mục ngắn gọn, liên kết đến toàn bộ `.agents/` |

## 5. Reusable Assets (Tái sử dụng trực tiếp)

1. Toàn bộ 18 file tham chiếu upstream tại `.agents/references/upstream/` (kèm `PROVENANCE.md` và `LICENSE`) — **giữ nguyên bản**.
2. `.agents/references/official-sources.md` và `.agents/references/technical-standards.md` — **tái sử dụng và liên kết từ policies**.
3. Nội dung chuyên môn của 12 skills hiện có — **tái sử dụng, chuẩn hóa tên thư mục và mở rộng đủ 10 mục chuẩn**.
4. Nội dung của `development-lifecycle.yaml`, `capability-dependencies.yaml`, `artifact-matrix.yaml` — **nâng cấp đầy đủ schema governance và di chuyển đúng vị trí**.
5. `docs/agent-foundation/` — **giữ nguyên làm lịch sử khởi tạo ban đầu**, không copy trùng sang `docs/00-project-foundation/`.

## 6. Proposed Modifications (Đánh giá tác động trước khi thực hiện)

- **Giữ nguyên**: `docs/agent-foundation/*`, `.agents/references/upstream/*`, 223 dòng gốc của `.gitignore`.
- **Cập nhật an toàn**: `.gitignore` (bổ sung rule bảo mật runtime ở cuối file), `README.md` (cập nhật tổng quan + cấu trúc thực tế), `AGENTS.md` (mở rộng điều phối 20 mục), `.agents/README.md`.
- **Di chuyển chuẩn hóa (zero duplicate)**:
  - `.agents/workflows/artifact-matrix.yaml` → `.agents/governance/artifact-matrix.yaml`
  - `.agents/workflows/capability-dependencies.yaml` → `.agents/governance/capability-dependencies.yaml`
  - Đổi tên 4 thư mục skill (`software-architecture` → `architecture-design`, `streamlit-dashboard` → `streamlit-development`, `security-compliance` → `security-review`, `documentation` → `technical-documentation`) và bổ sung `diagram-engineering`, `project-management`.
- **Tạo mới**: cấu trúc `src/object_scraper/` (chỉ boundary `__init__.py` + README, zero business logic), `tests/`, `config/`, `scripts/`, `data/samples/`, `logs/`, `pyproject.toml`, `requirements.txt`, `.env.example`, `.agents/roles/` (11 roles), `.agents/policies/` (10 policies), `.agents/templates/` (12 templates), `.agents/governance/` (7 YAML), `.agents/workflows/` (6 YAML), và hệ `docs/00-*` .. `docs/08-*` + `docs/diagrams/`.

## 7. Potential Risks

1. **Rủi ro stale references sau khi đổi tên/di chuyển file**: xử lý bằng kiểm định tự động toàn bộ Markdown links và YAML references ở P10.
2. **Rủi ro nhầm lẫn giữa single-agent mô phỏng nhiều vai trò và multi-agent thực tế**: ghi rõ cơ chế stage-based role switching trong `role-permissions.yaml`, `AGENTS.md`, và `PROJECT_ENGINEERING_FRAMEWORK_REPORT.md`; người dùng giữ quyền phê duyệt cuối (R02).
3. **Rủi ro `pytest.exe` cũ (Python 3.8) trên PATH**: ghi quy tắc bắt buộc `python -m pytest` trong `.venv` vào `testing-standards.md`, `coding-standards.md`, và `DEPLOYMENT_GUIDE.md`.
4. **Rủi ro Python 3.14 wheel compatibility**: ghi trong `CONSTRAINTS.md` và `RISK_REGISTER.md` (kiểm tra cài đặt thực tế khi bắt đầu triển khai code).
5. **Rủi ro scope creep triển khai code sớm**: tuân thủ nghiêm quy tắc chỉ dựng boundary stubs/docstrings, không viết logic scraping/UI/DB trong nhiệm vụ xây dựng framework này.
