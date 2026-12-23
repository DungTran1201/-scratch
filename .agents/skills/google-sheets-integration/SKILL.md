---
name: google-sheets-integration
description: Implements secure, batched, idempotent Google Sheets API v4 reading (input URLs) and synchronization (product catalog upsert) using gspread and google-auth with checkpointing and quota backoff. Use for sheets adapter and credential setup.
metadata:
  version: "2.0"
  phase: "P04-P05"
  owner: "R07"
  source_basis: "custom-repo-skill"
---

# Google Sheets Integration (`gspread` / API v4)

## 1. Metadata & Description
- **Skill ID**: `google-sheets-integration`
- **Primary Roles**: `R07` (Data Engineer), `R06` (Software Engineer), hỗ trợ `R09` (credential hygiene)
- **Description**: Đọc danh sách vật phẩm/URL từ Google Sheets và đồng bộ Product Catalog lên Google Sheets theo lô (batch), idempotent theo `product_key` + `content_hash`, tối thiểu quyền, và có retry backoff cho quota HTTP `429`/`5xx`.

## 2. Activation Conditions
- **Kích hoạt khi**: xây dựng/sửa adapter Google Sheets trong `infrastructure/`, cấu hình Service Account / OAuth, thiết kế header contract, hoặc viết contract tests giả lập `gspread`.
- **Không kích hoạt khi**: xuất file CSV/XLSX cục bộ (dùng `data-export`).

## 3. Responsibilities
- Bảo vệ credential ngoài repository và redact trong logs/UI errors.
- Đảm bảo batch upsert idempotent, không gọi API từng ô trong vòng lặp và không giữ DB lock khi gọi API ngoài.

## 4. Inputs
- `spreadsheet_id`, `worksheet_name`, đường dẫn credential từ `config/` / `.env` / SQLite `app_configuration`, danh sách `Product` DTO và `sync_history`.

## 5. Execution Steps
1. Nạp credential tối thiểu quyền (ưu tiên Service Account scope `https://www.googleapis.com/auth/spreadsheets`, thêm `drive.file` chỉ khi thật sự cần); chỉ đọc từ đường dẫn local/env đã gitignore.
2. Khi **đọc input**: kiểm tra header cột URL tồn tại, bỏ dòng trống, lọc trùng, trả về danh sách URL/metadata để qua URL guard.
3. Khi **đồng bộ output**: đối chiếu header dòng 1 khớp schema (nếu trống → ghi header; nếu lệch → fail rõ, không ghi đè sai cột).
4. Đọc một lần `product_key` → `row_index`, bỏ qua bản ghi có `content_hash` khớp `sync_checkpoints`; gom cập nhật qua `batch_update` và thêm mới qua `append_rows` theo chunk.
5. Dùng `value_input_option="RAW"` (kèm sanitize formula injection nếu cần) để chống công thức độc hại.
6. Bắt `APIError`: HTTP `429`/`5xx` → exponential backoff + jitter (tôn trọng `Retry-After`); HTTP `401`/`403`/`404` → fail rõ hướng dẫn kiểm tra quyền share spreadsheet. Chỉ cập nhật `sync_checkpoints` sau khi batch thành công.

## 6. Outputs
- Adapter Google Sheets (read & sync) trong `infrastructure/`.
- `SyncResult` (inserted, updated, skipped, failed, duration, error summary) và cập nhật `sync_checkpoints`.

## 7. Constraints
- Zero credentials/tokens trong Git, logs, hoặc thông báo lỗi UI.
- Zero per-cell API loop (`update_cell` trong vòng lặp).
- Unit/contract tests dùng fake client — không gọi Google Sheets thật trong CI.

## 8. Quality Checklist
- [ ] Đồng bộ 2 lần liên tiếp không tạo dòng trùng và skip được dòng không đổi.
- [ ] Chế độ `RAW` / formula guard đang bật.
- [ ] Phân loại lỗi `429`/`5xx` (transient) vs `401`/`403`/`404` (permanent) đúng.
- [ ] Không giữ transaction SQLite mở khi gọi Google Sheets API.
- [ ] Contract tests pass 100% với fake `gspread`.

## 9. Reference Materials
- [gspread Official Docs](https://docs.gspread.org/)
- [Google Sheets API v4 Python Quickstart](https://developers.google.com/sheets/api/quickstart/python)
- [.agents/policies/security-standards.md](../../policies/security-standards.md)
