---
name: data-export
description: Implements safe, deterministic CSV and XLSX product catalog exports and Excel input reading using pandas 3.x and openpyxl with UTF-8 compatibility and formula-injection defense. Use for Excel/CSV import-export adapters.
metadata:
  version: "2.0"
  phase: "P04-P05"
  owner: "R07"
  source_basis: "custom-repo-skill"
---

# Data Export & Excel I/O (pandas & openpyxl)

## 1. Metadata & Description
- **Skill ID**: `data-export`
- **Primary Roles**: `R07` (Data Engineer), `R06` (Software Engineer)
- **Description**: Đọc danh sách URL đầu vào từ Excel (`.xlsx`) và xuất Product Catalog ra CSV/XLSX nhất quán, hỗ trợ tiếng Việt UTF-8 trên Excel Windows, tương thích `pandas 3.x`, và chống CSV/Excel formula injection.

## 2. Activation Conditions
- **Kích hoạt khi**: xây dựng/sửa adapter đọc file Excel URL list hoặc xuất CSV/XLSX trong `infrastructure/`, thiết kế schema cột export, hoặc debug lỗi encoding/`NaN`/formula injection.
- **Không kích hoạt khi**: đồng bộ trực tiếp Google Sheets API (dùng `google-sheets-integration`).

## 3. Responsibilities
- Chuẩn hóa schema cột xuất & quy tắc đọc file Excel đầu vào.
- Bảo vệ người dùng khỏi CSV/Excel formula injection qua helper dùng chung.
- Bảo đảm round-trip chính xác với `pandas 3.x` và `openpyxl 3.1.5`.

## 4. Inputs
- DTO sản phẩm từ `application/`/`domain/`, file `.xlsx` URL input (nếu đọc), tùy chọn định dạng (`csv`/`xlsx`, encoding `utf-8-sig`/`utf-8`).

## 5. Execution Steps
1. Đọc Excel input: xác minh extension `.xlsx`, giới hạn kích thước/số dòng hợp lý, validate tên cột URL bắt buộc, bỏ dòng trống và lọc trùng URL (chuyển qua URL guard trước khi tạo job).
2. Xuất với thứ tự cột cố định (`product_key`, `product_name`, `category`, `description`, `material`, `dimensions`, `weight`, `color`, `product_features`, `source_url`, `primary_image_url`, `all_image_urls`, `image_count`, `extraction_status`, `scraped_at`, `updated_at`).
3. Xử lý `NaN`/`None` tường minh thành `""`; không dùng chained assignment (`pandas 3.x`).
4. Áp dụng helper sanitize formula injection (`=`, `+`, `-`, `@`, `\t`, `\r` → prefix `'` khi không phải số thuần).
5. CSV dùng `encoding="utf-8-sig"` mặc định (tùy chọn `utf-8`), `newline=""`; XLSX dùng `openpyxl` với freeze header (`A2`), auto-filter, column width giới hạn, sheet `Products` + tùy chọn `Images` & `Export Info`.
6. Khi lưu disk: kiểm tra path traversal và ghi atomic (file tạm → `os.replace`).

## 6. Outputs
- Adapter đọc Excel input & xuất CSV/XLSX trong `infrastructure/` (trả `bytes` cho FastAPI download response hoặc ghi file an toàn).

## 7. Constraints
- Không phụ thuộc `fastapi` hoặc UI framework trong adapter export/import.
- Không để formula chưa sanitize xuất ra CSV/XLSX.
- Phải xử lý an toàn dataset 0 dòng (vẫn xuất header hợp lệ).

## 8. Quality Checklist
- [ ] Tiếng Việt Unicode round-trip đúng trên CSV (`utf-8-sig`) và XLSX.
- [ ] Formula payloads (`=cmd|...`, `+SUM(...)`, `@HYPERLINK(...)`, `-1+1` dạng text) bị vô hiệu hóa.
- [ ] Tập rỗng không crash và có header chuẩn.
- [ ] Không lỗi chained assignment / deprecation trên `pandas 3.x`.
- [ ] Đọc ngược kiểm chứng bằng `openpyxl.load_workbook` và `csv.DictReader`.

## 9. Reference Materials
- [pandas Official Docs](https://pandas.pydata.org/docs/)
- [openpyxl Official Docs](https://openpyxl.readthedocs.io/)
- [OWASP CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection)
- [.agents/policies/security-standards.md](../../policies/security-standards.md)
