# Test Cases Catalog (Baseline)

- **Document ID**: `TC-CAT-001`
- **Status**: `BASELINE_NOT_EXECUTED` *(Chưa triển khai mã nguồn ứng dụng; toàn bộ trạng thái là `NOT_EXECUTED`)*
- **Date**: 2026-12-23
- **Owner**: `R08` (QA Engineer)

Đầy đủ 11 trường chuẩn theo [testing-standards.md](../../.agents/policies/testing-standards.md).

| Test Case ID | Requirement ID | Test Objective | Preconditions | Test Steps | Input Data | Expected Result | Actual Result | Status | Evidence | Defect Reference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `TC-001` | `FR-001` | Đọc URL từ file `.xlsx` hợp lệ, lọc trùng & dòng trống | Fixture Excel sẵn sàng | Gọi Excel reader adapter | `sample_urls.xlsx` (5 dòng, 1 trống, 1 trùng) | Trả về 3 URL duy nhất hợp lệ | Chưa chạy (chưa có code) | `NOT_EXECUTED` | Pending P06 | None |
| `TC-002` | `FR-002`, `NFR-001` | Chặn SSRF cho IP private/metadata và scheme `file://` | URL guard module sẵn sàng | Kiểm tra từng URL nguy hiểm | `http://169.254.169.254/`, `http://127.0.0.1/`, `file:///etc/passwd` | Tất cả bị từ chối với lỗi permanent | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-003` | `FR-002` | Đóng sạch `page`/`context`/`browser` khi gặp lỗi hoặc cancel | Fake/local Playwright | Mô phỏng exception giữa lúc fetch | Mock URL timeout | Zero browser context bị rò rỉ | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-004` | `FR-003` | Trích xuất đủ 9 thuộc tính từ HTML có JSON-LD | HTML fixture offline | Gọi `extract_product_draft(html, base_url)` | `product_jsonld.html` | Đúng tên, mô tả, category, material, dimensions, weight, color, features, source_url | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-005` | `FR-003` | Resolve ảnh tương đối, `srcset`, lazy-load & lọc trùng | HTML fixture offline | Gọi `extract_images` | `product_lazy_images.html` | URL tuyệt đối duy nhất, không có `data:`/pixel rác | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-006` | `FR-004` | Chuẩn hóa canonical URL (`product_key`) & dedup | Processing module | Chạy với URL có `utm_*` & `fbclid` | 2 URL cùng sản phẩm khác tracking params | Cùng `product_key` & cùng `content_hash` | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-007` | `FR-005`, `NFR-002` | SQLite WAL, FK cascade, upsert idempotent & concurrent R/W | SQLite tạm `tmp_path` | Upsert trùng + 1 writer/1 reader thread | 2 bản ghi sản phẩm | 1 dòng product, không lock error, xóa product cascade images | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-008` | `FR-006` | Tạo scraping job & cập nhật tiến trình hợp lệ | Worker + fake fetcher | Tạo job 3 URL (2 ok, 1 fail transient) | Job payload 3 URLs | Job chuyển `pending -> running -> partial`, counts `2 ok / 1 failed` | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-009` | `FR-006`, `NFR-002` | Retry cục bộ chỉ chạy lại URL lỗi `transient` (không retry `blocked`) | Job `partial` có 1 transient + 1 blocked | Gọi `retry_failed_items(job_id)` | Job ID mẫu | Chỉ item transient chạy lại; item `blocked` giữ nguyên | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-010` | `FR-006`, `NFR-002` | Hủy job giữa chừng & startup recovery job kẹt `running` | Fake fetcher có delay | Gửi cancel token; mô phỏng restart DB có job `running` | Active job ID | Job chuyển `cancelled`; sau restart job kẹt chuyển `interrupted` | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-011` | `FR-005`, `FR-006`, `NFR-003` | FastAPI endpoints, OpenAPI, StaticFiles HTML pages & WebSocket `/ws/events` + live HTML Dashboard render | `TestClient` + `E2E-BROWSER-001` | Chạy `test_fastapi_api.py` & `test_e2e_browser_001.py` | 0 & 1 sản phẩm UTF-8 | 200/202/204/400/404 chuẩn, WS `event_id`/`seq` tăng dần, HTML Dashboard render KPI + Canvas chart + Product table | Pass thực tế (`41/41 pytest`) | `PASS` | `docs/05-testing/evidence/e2e_html_dashboard.png`, `e2e_html_products.png` | None |
| `TC-012` | `FR-007`, `NFR-001` | Export CSV/XLSX tiếng Việt UTF-8 & chặn formula injection | Export adapter | Export bản ghi có tiếng Việt & `=CMD\|'...'` | 2 sản phẩm mẫu (1 có payload `=`) | Round-trip đúng dấu tiếng Việt; ô formula bị escape prefix `'` | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-013` | `FR-008`, `NFR-001` | Google Sheets batch sync idempotent + retry HTTP 429 + fail rõ 403 | Fake `gspread` client | Sync 2 lần liên tiếp; mô phỏng 429 & 403 | 3 sản phẩm + checkpoint | Lần 2 skip 3/3 (không trùng dòng); 429 backoff; 403 fail rõ; `RAW` mode | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
| `TC-014` | `NFR-001`, `NFR-004` | Config fail-fast & Secret redaction trong log/UI errors | Config & monitoring | Truyền token giả & config sai kiểu | `Authorization: Bearer fake-token-123` | Token bị redact `[REDACTED]`; config sai báo lỗi rõ ràng | Chưa chạy | `NOT_EXECUTED` | Pending P06 | None |
