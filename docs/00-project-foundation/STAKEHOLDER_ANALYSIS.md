# Stakeholder Analysis – Object Scraper Dashboard

- **Document ID**: `FND-STK-001`
- **Status**: `DRAFT`
- **Date**: 2026-12-23

| Stakeholder | Vai trò liên quan | Quan tâm chính | Mức độ ảnh hưởng | Quyền quyết định |
| --- | --- | --- | --- | --- |
| Người dùng / Chủ dự án | R02 – Product Owner (Human) | Phạm vi đúng nhu cầu, dữ liệu chính xác, an toàn credentials, dễ vận hành | Rất cao | Phê duyệt cuối cùng phạm vi, yêu cầu, ngưỡng chất lượng, thay đổi lớn & nghiệm thu release |
| Người vận hành danh mục (Operator) | Người dùng cuối Dashboard | Nạp Excel/Sheets nhanh, theo dõi job rõ ràng, retry dễ, xuất file không lỗi tiếng Việt | Cao | Phản hồi UX/Acceptance |
| AI Coding Agent (Single-Agent Execution) | Đảm nhiệm tuần tự R01, R03–R11 (hỗ trợ R02) | Quy tắc rõ ràng, biên module chặt, test deterministic, không đoán yêu cầu | Cao (thực thi) | Execute / Review / Recommend; **không** tự Approve nghiệp vụ cuối cùng |
| Chủ sở hữu website nguồn (Bên ngoài) | Tuân thủ scraping | Tôn trọng `robots.txt`, rate limit, không gây tải bất thường | Trung bình (tuân thủ) | Thiết lập chính sách truy cập website |
| Google Sheets API (Dịch vụ ngoài) | Tích hợp đồng bộ | OAuth/Service Account tối thiểu quyền, quota limit | Trung bình (phụ thuộc) | Giới hạn quota & phân quyền spreadsheet |
