# Software Requirements Specification (Baseline)

- **Document ID**: `SRS-001`
- **Status**: `DRAFT` *(Baseline cấp framework — chờ hoàn thiện P01 đầy đủ & phê duyệt của R02 / Người dùng)*
- **Date**: 2026-12-23
- **Owner**: `R03` (Business Analyst) | **Approver**: `R02` (Product Owner)

> Tham chiếu mẫu chuẩn: [srs-template.md](../../.agents/templates/srs-template.md). Phạm vi gốc: [PROJECT_SCOPE.md](../00-project-foundation/PROJECT_SCOPE.md).

## 1. Functional Requirements Baseline (`FR-*`)

| Req ID | Title | Priority | Description | Related UC |
| --- | --- | --- | --- | --- |
| `FR-001` | Input Ingestion (Excel / Sheets) | `P1` | Đọc danh sách URL sản phẩm từ file Excel (`.xlsx`) hoặc Google Sheets, bỏ dòng trống và lọc trùng. | `UC-001` |
| `FR-002` | Automated Browser Fetching | `P1` | Truy cập URL sản phẩm bằng Playwright (`playwright.sync_api`) qua SSRF guard và `robots.txt` mặc định. | `UC-002` |
| `FR-003` | HTML Text & Image Extraction | `P1` | Trích xuất text, URL ảnh sản phẩm và 9 nhóm thuộc tính (`Product Name`, `Description`, `Category`, `Material`, `Dimensions`, `Weight`, `Color`, `Product Features`, `Source URL`) cùng `raw_attributes_json`. | `UC-002` |
| `FR-004` | Normalization & Deduplication | `P1` | Chuẩn hóa dữ liệu, tạo `product_key` (canonical URL) và `content_hash` (SHA-256), gắn trạng thái `complete`/`partial`. | `UC-002` |
| `FR-005` | SQLite Persistence & Catalog | `P1` | Lưu sản phẩm, ảnh, jobs, items, logs và sync checkpoints trong SQLite (WAL); hỗ trợ tìm kiếm/lọc/xem chi tiết qua Product Catalog. | `UC-003` |
| `FR-006` | Scraping Job Management | `P1` | Tạo job từ danh sách URL, theo dõi tiến trình/logs/errors thời gian thực, hủy job và retry đúng URL lỗi transient. *(Chi tiết thử nghiệm tại Pilot Report)* | `UC-004` |
| `FR-007` | CSV/XLSX Export | `P2` | Xuất Product Catalog ra CSV (`utf-8-sig`/`utf-8`) và XLSX (OpenPyXL) kèm chống formula injection. | `UC-005` |
| `FR-008` | Google Sheets Sync | `P2` | Đồng bộ batch & idempotent Product Catalog lên Google Sheets (`gspread` + `content_hash` checkpoint + backoff 429/5xx). | `UC-006` |

## 2. Non-Functional Requirements Baseline (`NFR-*`)

| Req ID | Category | Requirement | Threshold Status |
| --- | --- | --- | --- |
| `NFR-001` | Security | SSRF guard, zero raw HTML XSS, SQL parameterized `?`, formula injection guard, redact secrets, không commit credentials/DB | `MANDATORY` |
| `NFR-002` | Reliability | Phân loại `transient` vs `permanent`; retry có backoff; startup recovery chuyển job kẹt `running` → `interrupted` | `MANDATORY` |
| `NFR-003` | Responsiveness | Scraping chạy ở worker thread nền; Dashboard cập nhật qua `@st.fragment` không chặn UI | `PROPOSED` *(chờ R02 duyệt ngưỡng latency)* |
| `NFR-004` | Portability | Chạy được trên Windows PowerShell 5.1 & Linux với Python `>=3.11`, `pathlib.Path`, `encoding="utf-8"` | `MANDATORY` |
| `NFR-005` | Testability | Unit & contract tests chạy 100% offline; SQLite test trên DB tạm thật | `MANDATORY` |

## 3. Liên kết tài liệu
- Use Cases: [USE_CASES.md](./USE_CASES.md) | User Stories: [USER_STORIES.md](./USER_STORIES.md)
- Traceability: [REQUIREMENT_TRACEABILITY_MATRIX.md](../06-acceptance/REQUIREMENT_TRACEABILITY_MATRIX.md)
