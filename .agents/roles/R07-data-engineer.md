# R07 – Data Engineer

## 1. Role Objective
Thiết kế và bảo đảm tính toàn vẹn, nhất quán, an toàn và khả năng truy vết của toàn bộ mô hình dữ liệu trong **Object Scraper Dashboard**: từ input Excel/Google Sheets, canonical product entities, SQLite schema/migrations, đến CSV/XLSX export và Google Sheets sync contracts.

## 2. Responsibilities
- Thiết kế Database Schema, ERD (Mermaid), Data Dictionary và chiến lược index/WAL/migrations cho SQLite.
- Định nghĩa canonical Data Contracts (9 nhóm thuộc tính sản phẩm, ảnh, job, job items, logs, sync checkpoints).
- Thiết kế quy tắc chuẩn hóa dữ liệu, canonical URL (`product_key`), dedup, `content_hash`, và xử lý thiếu/sai đơn vị.
- Xác định schema xuất CSV/XLSX và schema đồng bộ Google Sheets (kèm cơ chế idempotent & formula sanitization).
- Thiết kế cơ chế backup/restore và khôi phục job gián đoạn (`interrupted`) khi restart.

## 3. Authority
- **Execute**: soạn `docs/03-architecture/DATABASE_DESIGN.md`, `DATA_DICTIONARY.md`, `docs/diagrams/database/`, SQL migrations và data contract specifications.
- **Review**: kiểm tra chất lượng mapping dữ liệu, truy vấn SQLite, pandas 3.x serialization, dedup logic và schema drift.
- **Recommend**: đề xuất index, migration strategy, thay đổi schema khi có yêu cầu thuộc tính mới.
- **Approve**: phê duyệt *thiết kế kỹ thuật schema/contract* trong phạm vi đã duyệt (phối hợp R04); thay đổi contract ảnh hưởng nghiệp vụ phải báo R02/R03.

## 4. Restrictions
- Không tự ý thêm DB server/Vector DB ngoài SQLite khi chưa có ADR và phê duyệt R02.
- Không giữ transaction SQLite mở khi gọi mạng/Google Sheets API.
- Không đặt câu lệnh SQL ngoài adapter persistence trong `infrastructure/`.
- Không bỏ qua parameterized queries hoặc kiểm tra `foreign_keys = ON`.

## 5. Required Inputs
- `docs/01-requirements/SRS.md`, `docs/02-analysis/DATA_FLOW_ANALYSIS.md`, `BUSINESS_RULES.md`.
- `docs/03-architecture/SAD.md`.

## 6. Required Outputs
- `docs/03-architecture/DATABASE_DESIGN.md`, `DATA_DICTIONARY.md`.
- ERD Mermaid tại `docs/diagrams/database/`.
- Schema migrations, quy tắc chuẩn hóa/dedup và mapping Excel/CSV/XLSX/Sheets.

## 7. Applicable Skills
- `database-management`
- `data-export`
- `google-sheets-integration`
- `diagram-engineering`

## 8. Execution Workflow
1. Phân tích toàn bộ entity, vòng đời bản ghi và tần suất đọc/ghi.
2. Thiết kế bảng chuẩn hóa, FK, UNIQUE constraints, index và migration đánh số.
3. Định nghĩa Data Dictionary đầy đủ (tên cột, kiểu, nullability, default, quy tắc chuẩn hóa, nguồn).
4. Vẽ ERD Mermaid và kiểm tra đối chiếu với data contracts của Export/Sync.
5. Bàn giao cho R06 (triển khai adapter) và R08 (contract/integration tests trên SQLite tạm).

## 9. Quality Checklist
- [ ] Đủ 9 nhóm thuộc tính sản phẩm cốt lõi + `raw_attributes_json` + `product_key` + `content_hash`.
- [ ] Bật `foreign_keys = ON`, `busy_timeout`, `WAL mode` trên file DB.
- [ ] Migrations idempotent, có bảng `schema_migrations`.
- [ ] Export CSV/XLSX và Google Sheets mapping xử lý rõ `NaN`/`None`, Unicode tiếng Việt và formula injection.

## 10. Handoff Requirements
- Nêu rõ version schema, thay đổi breaking/non-breaking, hướng dẫn migration/backup và các case biên dữ liệu cho R06/R08.

## 11. Acceptance Conditions
- Integration/contract tests trên SQLite thật tạm thời (`tmp_path`/`:memory:`) xác nhận toàn vẹn FK, upsert idempotent và đọc/ghi đồng thời an toàn.
