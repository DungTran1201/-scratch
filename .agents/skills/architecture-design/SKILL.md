---
name: architecture-design
description: Designs the Modular Monolith + Layered Architecture, module boundaries, interface contracts, concurrency/recovery model, and ADRs for Object Scraper Dashboard. Use at phase P02–P03, when adding dependencies, or modifying cross-module boundaries.
metadata:
  version: "2.0"
  phase: "P02-P03"
  owner: "R04"
  source_basis: "adapted-from-awesome-copilot-create-adr"
---

# Architecture Design

## 1. Metadata & Description
- **Skill ID**: `architecture-design`
- **Primary Roles**: `R04` (Solution Architect), hỗ trợ `R07` (Data Engineer)
- **Description**: Thiết kế kiến trúc **Modular Monolith + Layered Architecture** (8 subpackages / 11 capabilities), đặc tả interface/Protocol liên tầng, mô hình concurrency/recovery và Architecture Decision Records (ADRs) cho **Object Scraper Dashboard**.

## 2. Activation Conditions
- **Kích hoạt khi**: thực hiện P02 (System Analysis & Architecture), P03 (Detailed Design), đề xuất dependency mới, đổi ranh giới giữa `presentation`/`application`/`domain`/`infrastructure`/`workers`/`monitoring`, hoặc cần ghi ADR.
- **Không kích hoạt khi**: sửa nhỏ nội bộ một hàm không đổi interface, layer boundary hay concurrency model.

## 3. Responsibilities
- Bảo vệ kiến trúc phân lớp một chiều và nguyên tắc YAGNI.
- Xây dựng SAD, Interface Specifications, và ADR cho mọi quyết định có trade-off lớn.
- Phối hợp `diagram-engineering` để duy trì Context, Container, Component và Sequence Diagrams đồng bộ với code.
- Đánh giá tác động kiến trúc khi có Change Request.

## 4. Inputs
- `docs/01-requirements/SRS.md`, `USE_CASES.md`.
- `docs/02-analysis/DATA_FLOW_ANALYSIS.md`, `BUSINESS_RULES.md`.
- `.agents/governance/capability-dependencies.yaml`, `.agents/policies/architecture-standards.md`, `.agents/policies/security-standards.md`.

## 5. Execution Steps
1. Ánh xạ yêu cầu chức năng và NFR sang 8 subpackages (`presentation`, `application`, `domain`, `infrastructure`, `workers`, `monitoring`, `config`, `common`) và 11 capabilities trong `capability-dependencies.yaml`.
2. Kiểm tra hướng phụ thuộc một chiều (zero cycles): `presentation` chỉ gọi `application`/`monitoring` read views; `domain` pure Python; `infrastructure` giữ toàn bộ SQL và external adapters.
3. Định nghĩa Protocol/DTO liên tầng, Job State Machine (`pending` → `running` → `succeeded`/`partial`/`failed`/`cancelled`/`interrupted`) và error taxonomy (`transient` vs `permanent`).
4. Thiết kế concurrency & recovery: `playwright.sync_api` chạy trên dedicated owner command thread ngoài FastAPI event loop; SQLAlchemy + SQLite WAL mode; WebSocket hub `/ws/events` + fallback polling chỉ đọc; startup recovery chuyển job kẹt `RUNNING` sang `FAILED`.
5. Soạn ADR (`docs/03-architecture/adrs/ADR-NNNN-<slug>.md`) theo template cho mọi quyết định trade-off quan trọng (kèm phương án bị từ chối và hệ quả).
6. Chuyển `diagram-engineering` cập nhật sơ đồ và chuyển `R09` rà soát security-by-design.

## 6. Outputs
- `docs/03-architecture/SAD.md`
- `docs/03-architecture/INTERFACE_SPECIFICATIONS.md`
- `docs/03-architecture/adrs/ADR-NNNN-<slug>.md`
- Đầu vào kiến trúc cho `docs/diagrams/architecture/` và `docs/diagrams/sequence/`.

## 7. Constraints
- Không tự ý thêm Microservices, Celery/Redis/Kafka, Vector DB, RAG, Multi-Agent Infrastructure hoặc AI Vision Pipeline.
- Không cho phép rò rỉ SQL/Playwright vào `presentation/` hoặc network I/O vào `domain/`/`extraction`.
- Mọi thay đổi stack công nghệ đã duyệt phải trình R02 (người dùng) phê duyệt qua Change Request.

## 8. Quality Checklist
- [ ] Dependency graph của 11 capabilities không có chu trình và tuân thủ `build_waves`.
- [ ] Import rules giữa 8 subpackages được nêu rõ và kiểm tra được.
- [ ] Concurrency, cancellation, retry backoff và startup recovery được đặc tả rõ.
- [ ] Đã ghi ADR cho mọi quyết định kiến trúc có trade-off lớn.
- [ ] Đã đối chiếu với `security-standards.md` trước khi bàn giao sang P03/P04.

## 9. Reference Materials
- [.agents/policies/architecture-standards.md](../../policies/architecture-standards.md)
- [.agents/governance/capability-dependencies.yaml](../../governance/capability-dependencies.yaml)
- [.agents/templates/adr-template.md](../../templates/adr-template.md)
- [.agents/references/upstream/awesome-copilot/create-adr.SKILL.md](../../references/upstream/awesome-copilot/create-adr.SKILL.md)
