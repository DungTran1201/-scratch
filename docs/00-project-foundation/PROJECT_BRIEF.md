# Project Brief – Object Scraper Dashboard

- **Document ID**: `FND-BRIEF-001`
- **Status**: `DRAFT` (Chờ phê duyệt nghiệp vụ của Product Owner / Người dùng)
- **Date**: 2026-12-23
- **Owner**: R02 – Product Owner / R03 – Business Analyst

## 1. Bối cảnh & Vấn đề

Người dùng vận hành danh mục sản phẩm cần thu thập thông tin chi tiết từ nhiều URL website (tên, mô tả, danh mục, vật liệu, kích thước, trọng lượng, màu sắc, đặc điểm, ảnh và URL nguồn), nhưng việc copy-paste thủ công từ trình duyệt sang Excel/Google Sheets chậm, dễ sót dữ liệu, dễ trùng lặp và khó theo dõi lỗi.

## 2. Mục tiêu sản phẩm

Xây dựng ứng dụng **Object Scraper Dashboard** gọn nhẹ, chạy cục bộ (HTML5/CSS3/Vanilla JS + FastAPI + Playwright/Chrome Stable + SQLAlchemy/SQLite), cho phép:
- Nạp danh sách URL vật phẩm từ Excel hoặc Google Sheets.
- Tự động thu thập text, thuộc tính sẵn có và URL ảnh bằng trình duyệt headless.
- Lưu trữ tập trung Product Catalog trong SQLite, theo dõi tiến trình/log/lỗi/retry theo thời gian thực.
- Xuất CSV/XLSX an toàn và đồng bộ idempotent lên Google Sheets.

## 3. Tiêu chí thành công (cấp dự án)

- Thu thập ổn định các URL sản phẩm hợp lệ và giữ nguyên truy vết nguồn (`source_url`, `scraped_at`, `content_hash`).
- Không làm treo giao diện Dashboard khi đang scraping; hỗ trợ hủy và retry đúng URL lỗi.
- Xuất CSV/XLSX hiển thị đúng tiếng Việt và chống formula injection; đồng bộ Google Sheets không tạo dòng trùng lặp.
- Đáp ứng đầy đủ Quality Gates trước khi người dùng (R02) phê duyệt phát hành.

## 4. Quyền phê duyệt

Người dùng giữ quyền phê duyệt cuối cùng đối với yêu cầu, phạm vi, thay đổi kiến trúc lớn, ngưỡng chất lượng (coverage/performance), và nghiệm thu nghiệp vụ.
