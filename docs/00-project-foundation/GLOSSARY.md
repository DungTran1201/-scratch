# Glossary – Object Scraper Dashboard

- **Document ID**: `FND-GLS-001`
- **Status**: `ACTIVE`
- **Date**: 2026-12-23

| Thuật ngữ | Định nghĩa chuẩn trong dự án |
| --- | --- |
| **Product Catalog** | Tập hợp sản phẩm chuẩn hóa được lưu trong SQLite và quản lý trên Dashboard (tìm kiếm, lọc, xem chi tiết, đánh dấu chất lượng). |
| **Product Key (`product_key`)** | Khóa định danh ổn định của một sản phẩm (hash từ canonical `source_url` đã loại tracking params), dùng cho upsert và đồng bộ idempotent. |
| **Content Hash (`content_hash`)** | Mã SHA-256 tính trên payload thuộc tính chuẩn hóa; giúp phát hiện thay đổi và bỏ qua các dòng chưa đổi khi đồng bộ Google Sheets. |
| **Scraping Job** | Một phiên thu thập dữ liệu gồm danh sách URL (`scrape_job_items`), cấu hình chạy, trạng thái tổng thể và tập log liên quan. |
| **Job Item** | Một URL sản phẩm đơn lẻ nằm trong Scraping Job; có trạng thái riêng (`pending`, `running`, `succeeded`, `partial`, `failed`, `blocked`, `cancelled`) để hỗ trợ retry cục bộ. |
| **Transient Error** | Lỗi tạm thời có thể retry (timeout, mất kết nối tạm, HTTP `429`/`500`/`502`/`503`/`504`, SQLite busy). |
| **Permanent Error** | Lỗi cố định không retry tự động (URL sai định dạng, SSRF block, HTTP `400`/`401`/`403`/`404`, lỗi xác thực credential). |
| **Idempotent Sync** | Chạy đồng bộ Google Sheets nhiều lần với cùng dữ liệu nguồn không tạo dòng trùng lặp và chỉ cập nhật bản ghi có `content_hash` thay đổi. |
| **Quality Gate** | Tập điều kiện kiểm tra bắt buộc giữa hai phase/trạng thái; không được bỏ qua nếu chưa có `WAIVED` được người có thẩm quyền duyệt. |
| **DoR / DoD** | Definition of Ready (điều kiện chuyển task sang `IN_PROGRESS`) / Definition of Done (điều kiện hoàn tất kỹ thuật, **chưa** đồng nghĩa Acceptance Approved). |
| **RTM** | Requirement Traceability Matrix — ma trận ánh xạ `Requirement → Design/Module → Task → Test Case → Acceptance Evidence`. |
| **Stage-based Role Switching** | Cơ chế trong môi trường single-agent: một AI Coding Agent tuần tự đảm nhiệm các role (R01, R03–R11) theo từng bước và ghi tách biệt trách nhiệm; không giả lập đa agent độc lập. |
| **SSRF Guard** | Lớp kiểm tra URL chặn truy cập scheme ngoài `http`/`https` và IP nội bộ/loopback/link-local/cloud metadata (`169.254.169.254`, v.v.). |
| **Formula Injection** | Nguy cơ dữ liệu text bắt đầu bằng `=`, `+`, `-`, `@`, `\t`, `\r` bị thực thi như công thức khi mở trên Excel hoặc Google Sheets. |
