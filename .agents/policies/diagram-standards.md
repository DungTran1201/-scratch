# Diagram Standards Policy

- **Policy ID**: `POL-DIAG-001`
- **Status**: `MANDATORY`
- **Applies To**: `docs/diagrams/**` và các khối Mermaid trong tài liệu

## Rules

1. **Standard Format**: Sử dụng **Mermaid** làm chuẩn diagram-as-code duy nhất cho toàn bộ biểu đồ trong repository.
2. **Supported Types Only**: Chỉ dùng các loại biểu đồ tương thích rộng: `flowchart TD/LR/TB` (Use Case, BPMN/Swimlane bằng `subgraph`, Context, Container, Component, Activity, Deployment), `erDiagram` (ERD), `sequenceDiagram` (Sequence), `stateDiagram-v2` (State Machine).
3. **Purpose & Traceability**: Mọi biểu đồ **phải** có:
   - Diagram ID duy nhất (`DIAG-*`).
   - Tên và mục tiêu rõ ràng (cấm vẽ biểu đồ chỉ để trang trí).
   - Liên kết trực tiếp tới Requirement ID (`FR-*`/`UC-*`), Architecture/Design doc, hoặc Entity liên quan.
   - Mô tả ngắn 1–3 dòng giải thích phạm vi/ý nghĩa.
4. **Syntax Safety**:
   - Mọi nhãn nút chứa ký tự đặc biệt (`()`, `[]`, `/`, `:`, `,`) **phải** đặt trong dấu ngoặc kép (ví dụ `A["Worker (Playwright)"]`).
   - Cấm nhúng thẻ HTML trong nhãn Mermaid.
   - Mọi khối `subgraph`, `alt`, `opt`, `loop`, `par` phải đóng đủ `end`; dấu ngoặc kép phải cân bằng.
5. **Folder Organization**: Đặt file biểu đồ riêng theo đúng nhóm: `business/`, `architecture/`, `database/`, `sequence/`, `workflows/`.
6. **Synchronization**: Khi thay đổi requirements, schema DB, kiến trúc hoặc job state machine, biểu đồ liên quan **phải** được cập nhật trong cùng tác vụ.
7. **Validation Honesty**: Kiểm tra cú pháp tự động ở P10; nếu môi trường không có `mmdc` (Mermaid CLI) để render ảnh kiểm chứng trực quan, bắt buộc ghi rõ giới hạn này trong báo cáo.
