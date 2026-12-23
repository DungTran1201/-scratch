---
name: diagram-engineering
description: Authors, maintains, and validates Mermaid diagram-as-code artifacts (Use Case, Flowchart/Swimlane, Context, Container, Component, ERD, Sequence, Activity, State Machine, Deployment). Use whenever creating or updating diagrams under docs/diagrams/ or embedding Mermaid in docs.
metadata:
  version: "1.0"
  phase: "P01-P04"
  owner: "R04"
  source_basis: "custom-repo-skill"
---

# Diagram Engineering (Mermaid)

## 1. Metadata & Description
- **Skill ID**: `diagram-engineering`
- **Primary Roles**: `R04` (Solution Architect), `R03` (Business Analyst), `R07` (Data Engineer), `R05` (UI/UX Designer)
- **Description**: Xây dựng, chuẩn hóa và kiểm tra cú pháp biểu đồ **Mermaid** theo hướng diagram-as-code, bảo đảm mỗi biểu đồ có mục tiêu rõ ràng, gắn với Requirement/Design ID và phản ánh đúng kiến trúc/mã nguồn thực tế.

## 2. Activation Conditions
- **Kích hoạt khi**: tạo hoặc cập nhật biểu đồ trong `docs/diagrams/` (`business/`, `architecture/`, `database/`, `sequence/`, `workflows/`) hoặc nhúng khối `mermaid` trong SRS/SAD/Design/Pilot Report.
- **Không kích hoạt khi**: sửa văn bản thuần không thay đổi luồng, cấu trúc, quan hệ dữ liệu hay state machine.

## 3. Responsibilities
- Chọn đúng loại biểu đồ Mermaid khớp mục đích giao tiếp (tránh vẽ biểu đồ hình thức).
- Đảm bảo nhãn nút, quan hệ, tên bảng/entity và trạng thái khớp `GLOSSARY.md`, YAML và source code.
- Kiểm tra cú pháp Mermaid trước khi bàn giao (tương thích renderer GitHub / VS Code / Antigravity).

## 4. Inputs
- Requirements (`FR-*`, `UC-*`), Business Process, SAD/Interface Specs, Database Design, State Machine specs.
- `.agents/policies/diagram-standards.md`, `.agents/templates/diagram-template.md`.

## 5. Execution Steps
1. Xác định rõ mục tiêu biểu đồ, đối tượng đọc và tài liệu/ID liên kết (`FR-*`, `UC-*`, `ADR-*`, `TBL-*`).
2. Chọn loại Mermaid được hỗ trợ chuẩn:
   - Business/Use Case/Activity/Flowchart/Swimlane → `flowchart TD` hoặc `flowchart LR` (dùng `subgraph` làm swimlane/boundary).
   - Context / Container / Component / Deployment → `flowchart TB` / `flowchart LR` (tránh cú pháp beta không tương thích rộng nếu không cần).
   - Data model / ERD → `erDiagram`.
   - Interaction flows → `sequenceDiagram`.
   - Job / Item lifecycle → `stateDiagram-v2`.
3. Đặt metadata đầu file (ID, Title, Purpose, Linked Requirements/Docs, Last Updated, Owner).
4. Quote mọi nhãn chứa ký tự đặc biệt `()`, `[]`, `/`, `:`, `,` (ví dụ: `node["Label (Info)"]`); không dùng thẻ HTML trong label.
5. Kiểm tra cấu trúc cú pháp (`subgraph`/`end`, `alt`/`opt`/`loop`/`end`, dấu ngoặc kép cân bằng, không trùng node ID gây vòng nối sai).
6. Đối chiếu từng thành phần trong diagram với file YAML/tài liệu tương ứng; đặt file vào đúng nhóm dưới `docs/diagrams/`.

## 6. Outputs
- File `.md` chứa metadata + khối ` ```mermaid ... ``` ` tại:
  - `docs/diagrams/business/`
  - `docs/diagrams/architecture/`
  - `docs/diagrams/database/`
  - `docs/diagrams/sequence/`
  - `docs/diagrams/workflows/`

## 7. Constraints
- Không vẽ biểu đồ chỉ để làm đẹp tài liệu.
- Không dùng HTML tags, CSS inline hoặc tính năng Mermaid thử nghiệm dễ lỗi renderer.
- Khi requirements, schema DB, hoặc architecture thay đổi, biểu đồ liên quan bắt buộc được cập nhật đồng bộ.

## 8. Quality Checklist
- [ ] File biểu đồ có Diagram ID, mục tiêu, mô tả ngắn và liên kết tới Req/Design ID.
- [ ] Đúng loại biểu đồ Mermaid chuẩn (`flowchart`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`).
- [ ] Nhãn có ký tự đặc biệt đã được đặt trong dấu ngoặc kép; `subgraph`/`alt`/`end` cân bằng.
- [ ] Tên module, entity, trạng thái khớp 100% `GLOSSARY.md` và `capability-dependencies.yaml`.
- [ ] Đã kiểm tra cú pháp bằng script validation (và ghi rõ nếu chưa có `mmdc` để render ảnh SVG/PNG).

## 9. Reference Materials
- [.agents/policies/diagram-standards.md](../../policies/diagram-standards.md)
- [.agents/templates/diagram-template.md](../../templates/diagram-template.md)
- [Mermaid Official Docs](https://mermaid.js.org/intro/)
