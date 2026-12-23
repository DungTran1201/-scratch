# Risk Register – Object Scraper Dashboard

- **Document ID**: `PM-RSK-001`
- **Status**: `ACTIVE`
- **Last Updated**: `2026-12-23`
- **Owner**: `R01` (Orchestrator) / `R09` (Security Reviewer)

| Risk ID | Description | Probability | Impact | Severity | Mitigation | Contingency | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `RSK-001` | Website nguồn thay đổi cấu trúc HTML/selector làm trích xuất thiếu hoặc sai | High | High | `HIGH` | Multi-strategy extraction (JSON-LD → OG → semantic HTML), giữ `raw_attributes_json`, fixtures hồi quy | Gắn cờ `partial`/`incomplete`, cập nhật parser kèm regression fixture | `R06` | `OPEN` |
| `RSK-002` | Website chặn automation / trả CAPTCHA hoặc rate-limit HTTP `429` | High | Medium | `HIGH` | Per-domain delay, jitter, tôn trọng `Retry-After`, giảm concurrency | Đánh dấu `blocked`, dừng URL, báo người dùng (cấm bypass CAPTCHA) | `R06` | `OPEN` |
| `RSK-003` | Website không cho phép scraping trong `robots.txt` / ToS | Medium | High | `HIGH` | Bật kiểm tra `robots.txt` mặc định (`SCRAPER_RESPECT_ROBOTS_TXT=true`) | Bỏ qua URL bị cấm và ghi log lý do rõ ràng | `R09` | `OPEN` |
| `RSK-004` | Product matching sai (ghép nhầm sản phẩm/biến thể hoặc tracking params) | Medium | High | `HIGH` | Canonical URL chuẩn hóa để tạo `product_key`, unit tests đa dạng URL | Cho phép rà soát/sửa thủ công trong Product Catalog và giữ `source_url` gốc | `R07` | `OPEN` |
| `RSK-005` | Trang sản phẩm thiếu hình ảnh hoặc thiếu thông số (material/dimensions/weight...) | High | Medium | `MEDIUM` | Hỗ trợ lazy-load (`srcset`/`data-src`), đánh dấu `partial` rõ ràng, cấm bịa dữ liệu | Hiển thị bộ lọc "Incomplete products" trên Catalog để người dùng bổ sung | `R07` | `OPEN` |
| `RSK-006` | Vượt Google Sheets API quota (HTTP `429`) khi đồng bộ lớn | Medium | Medium | `MEDIUM` | Batch update/append theo chunk + checkpoint skip unchanged + exponential backoff | Hàng đợi retry sau; hỗ trợ export XLSX dự phòng cục bộ | `R07` | `OPEN` |
| `RSK-007` | Lộ credentials (`.env`, Service Account JSON, `token.json`, cookies) | Low | Critical | `HIGH` | Cập nhật `.gitignore`, nạp ngoài repo, `SecretRedactionFilter`, pre-handoff `git status` | Xoay vòng/thu hồi key ngay lập tức và xóa khỏi tracking | `R09` | `MITIGATED` |
| `RSK-008` | Dữ liệu trùng lặp trong SQLite hoặc Google Sheets | Medium | Medium | `MEDIUM` | UNIQUE `product_key`, upsert idempotent SQLite & checkpoint Google Sheets | Chạy dedup audit script & Force Full Resync có xác nhận | `R07` | `OPEN` |
| `RSK-009` | Worker Playwright bị treo, rò rỉ Chromium hoặc kẹt job `running` sau crash | Medium | High | `HIGH` | Timeout rõ ràng, đóng `page`/`context`/`browser` trong `finally`, startup recovery | Chuyển job kẹt sang `interrupted` để retry an toàn | `R06` | `OPEN` |
| `RSK-010` | Dashboard hiển thị sai trạng thái job hoặc race condition SQLite | Medium | High | `HIGH` | SQLite WAL + `busy_timeout=5000`, single source of truth, `@st.fragment` chỉ đọc | Nút Refresh thủ công & integration test concurrent R/W | `R06` | `OPEN` |
| `RSK-011` | `pytest.exe` (Python 3.8) trên PATH & khả năng thiếu wheel Python `3.14.10` | Medium | Medium | `MEDIUM` | Bắt buộc `.venv` (Python `>=3.11`) và `python -m pytest` | Chuyển `.venv` sang Python `3.12` hoặc `3.13` khi cài deps ở P04 | `R01` | `OPEN` |
