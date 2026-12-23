# Project Scope – Object Scraper Dashboard

- **Document ID**: `FND-SCP-001`
- **Status**: `DRAFT` (Chờ phê duyệt cuối của R02 – Product Owner / Người dùng)
- **Date**: 2026-12-23

## 1. Trong phạm vi (In-Scope)

1. Đọc danh sách vật phẩm / URL sản phẩm từ Excel (`.xlsx`) hoặc Google Sheets.
2. Mở trình duyệt tự động bằng Playwright để truy cập URL sản phẩm (tuân thủ SSRF guard và `robots.txt` mặc định).
3. Trích xuất nội dung text từ HTML và đường dẫn ảnh sản phẩm (tùy chọn tải ảnh an toàn khi bật cấu hình).
4. Thu thập và chuẩn hóa 9 nhóm thuộc tính cốt lõi: `Product Name`, `Description`, `Category`, `Material`, `Dimensions`, `Weight`, `Color`, `Product Features`, `Source URL` (kèm `raw_attributes_json` cho thuộc tính mở rộng).
5. Lưu trữ tập trung Product Catalog, scraping jobs, job items, logs và sync checkpoints trong SQLite.
6. Xuất dữ liệu CSV và XLSX bằng Pandas & OpenPyXL (UTF-8, chống formula injection).
7. Đồng bộ dữ liệu batch & idempotent lên Google Sheets qua `gspread` / Google Sheets API v4.
8. Quản lý Product Catalog (tìm kiếm, lọc, xem chi tiết, đánh dấu incomplete/trùng lặp).
9. Dashboard HTML5/CSS3/Vanilla JS + FastAPI/WebSocket theo dõi tiến trình thời gian thực, quản lý scraping jobs, logs, errors, cancel và retry.

## 2. Ngoài phạm vi (Out-of-Scope / Non-Goals)

- Không xây dựng Microservices, message broker ngoài (Celery, Redis, Kafka, RabbitMQ).
- Không tích hợp Vector Database, RAG, Multi-Agent Infrastructure hoặc AI Vision Pipeline nếu chưa có yêu cầu và ADR được người dùng phê duyệt.
- Không xây dựng cơ chế vượt CAPTCHA, anti-bot challenge, paywall, hoặc bypass access control.
- Không triển khai ứng dụng web đa người dùng/multi-tenant công khai có authentication phức tạp ở giai đoạn đầu.
- Không tự động suy diễn/bịa thuộc tính sản phẩm không có trong HTML nguồn.

## 3. Tiêu chí kiểm soát thay đổi phạm vi

Mọi yêu cầu thêm/bớt hạng mục trong mục 1 hoặc 2 phải đi qua quy trình Change Management trong [project-management-lifecycle.yaml](../../.agents/workflows/project-management-lifecycle.yaml) và được R02 (Người dùng) phê duyệt.
