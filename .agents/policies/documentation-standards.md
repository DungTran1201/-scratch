# Documentation Standards Policy

- **Policy ID**: `POL-DOC-001`
- **Status**: `MANDATORY`
- **Applies To**: `README.md`, `AGENTS.md`, `docs/**`, `.agents/**`

## Rules

1. **Framework & Structure**: Tài liệu kỹ thuật/vận hành tổ chức theo khung Diátaxis (Tutorial / How-to / Reference / Explanation); tài liệu quản trị và dự án đặt đúng thư mục `docs/00-*` .. `docs/08-*`.
2. **Required Metadata**: Mỗi tài liệu chính trong `docs/` **phải** có header metadata ngắn gọn gồm tối thiểu: `Document ID`, `Status`, `Date` (hoặc `Last Updated`), và `Owner` (Role ID).
3. **Language Consistency**: Thuật ngữ nghiệp vụ tuân theo [GLOSSARY.md](../../docs/00-project-foundation/GLOSSARY.md). Code/ID/YAML key/path dùng tiếng Anh; văn bản nghiệp vụ/báo cáo dùng tiếng Việt nhất quán.
4. **Truth & Freshness**:
   - Mọi đường dẫn file, tên module, biến môi trường, và lệnh CLI phải khớp thực tế repository.
   - Tài liệu của phần chưa triển khai code bắt buộc ghi nhãn trạng thái trung thực (`BASELINE`, `DRAFT`, `PENDING_IMPLEMENTATION`, hoặc `TEMPLATE`).
   - Lệnh ví dụ trên Windows phải chạy được trên PowerShell 5.1 (không dùng `&&` hay `rm -rf`).
5. **DRY Documentation**: Cấm sao chép toàn văn nội dung Skills/Policies vào `AGENTS.md` hoặc `README.md`; sử dụng liên kết Markdown tương đối.
6. **Link Integrity**: Mọi liên kết Markdown tương đối phải trỏ tới file thực sự tồn tại.
7. **Templates & Artifact Matrix**: Tài liệu mới thuộc nhóm chuẩn phải khởi tạo từ `.agents/templates/` và tuân theo `.agents/governance/artifact-matrix.yaml`.
