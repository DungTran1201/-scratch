# MVP V0.1 Specification – Object Scraper Dashboard

- **Document ID**: `SRS-MVP-001`
- **Version**: `0.1`
- **Status**: `BASELINE_ACTIVE` *(Triển khai theo chỉ thị R02 – Người dùng; phê duyệt nghiệm thu cuối cùng vẫn thuộc R02)*
- **Date**: `2026-12-23`
- **Owner**: `R03` (Business Analyst) | **Approver**: `R02` (Product Owner)

## 1. Purpose & Scope
Phiên bản **MVP V0.1** của **Object Scraper Dashboard** cho phép người dùng tự khởi chạy **Google Chrome Stable** thật với persistent automation profile riêng (`%LOCALAPPDATA%\ObjectScraper\BrowserProfile`), nhập URL sản phẩm, quan sát Chrome điều hướng và trích xuất HTML/ảnh/thuộc tính, lưu SQLite, quản lý Product Catalog, theo dõi tiến trình scraping thời gian thực trên Dashboard, xuất CSV/XLSX và cấu hình đồng bộ Google Sheets độc lập.

**Non-goals (MVP V0.1)**: AI Agent tự quyết định vật phẩm, RAG/Vector DB, Graph Memory, AI Vision Pipeline, Microservices, Distributed Browser Infrastructure, scraping đa máy, tự động đăng nhập Google, vượt CAPTCHA/access control, hoặc đọc/sao chép profile Chrome cá nhân.

## 2. Functional Requirements (`FR-01`..`FR-07`)

| Req ID | Group | Description | Priority | Acceptance Criteria |
| --- | --- | --- | --- | --- |
| `FR-001` (`FR-01`) | Browser Profile Management | Phát hiện Google Chrome Stable; tạo/quản lý persistent profile riêng (`%LOCALAPPDATA%\ObjectScraper\BrowserProfile`); launch/close; giữ cookies/localStorage qua các lần chạy; không đụng profile cá nhân; kiểm tra `chrome://version` Profile Path | `P1` | `AC-BR-001`..`AC-BR-010` |
| `FR-002` (`FR-02`) | URL Input | Nhập URL HTTP/HTTPS, kiểm tra định dạng & SSRF (chặn localhost/private/internal cả ban đầu lẫn redirect), tạo scraping job, hiển thị URL đang xử lý, ghi nhận initial URL và final URL sau redirect | `P1` | `AC-URL-001`..`AC-URL-007` |
| `FR-003` (`FR-03`) | Web Scraping | Điều hướng Chrome thật hiển thị trực tiếp, chờ trang tải, lấy HTML (giới hạn kích thước), trích xuất page title, meta description, main text, ảnh/image URLs, OG, JSON-LD, material, dimensions, weight, color, features kèm source; không bịa thuộc tính thiếu | `P1` | `AC-SCR-001`..`AC-SCR-007` |
| `FR-004` (`FR-04`) | Product Catalog | Hiển thị sản phẩm (thumbnail, name, category, material, dimensions, weight, source URL, status, last updated), search, filter, sort, pagination, product detail, image preview, mở nguồn, retry scraping | `P1` | `AC-UI-005`, `AC-DATA-001` |
| `FR-005` (`FR-05`) | Dashboard & Job Manager | Metrics (Total Products, Total/Success/Running/Pending/Failed Jobs, Success Rate), Browser Profile Status card, realtime job monitoring (`PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, `CANCELLED`), Recent Activities, Add URL, Start, Cancel, Retry, View Logs | `P1` | `AC-UI-001`..`AC-UI-004` |
| `FR-006` (`FR-06`) | Data Management | SQLite persistence (8 bảng), export CSV/XLSX (all/selected products, scraping results, image URLs, job reports) giữ đúng Unicode tiếng Việt & chống formula injection, dedup & lịch sử cập nhật | `P1` | `AC-DATA-001`..`AC-DATA-005` |
| `FR-007` (`FR-07`) | Google Sheets Integration | Cấu hình kết nối, xác thực Service Account/OAuth path an toàn, mapping, batch upsert idempotent (`RAW`), SyncHistory, xử lý lỗi API; hoạt động **độc lập** (chưa cấu hình credentials vẫn dùng đầy đủ scraping & local DB) | `P2` | `AC-ENG-001`, `AC-ENG-005` |

## 3. Non-Functional Requirements (`NFR-*`)

| Req ID | Category | Specification | Verification |
| --- | --- | --- | --- |
| `NFR-001` | Security | SSRF guard (scheme + private/loopback/link-local/metadata IP ở cả URL đầu vào & redirect), zero raw HTML XSS, parameterized SQL `?`, formula-injection guard, secret redaction, không commit credentials/profile/DB | `bandit`, security unit tests, `SECURITY_REVIEW.md` |
| `NFR-002` | Browser Isolation | Dùng duy nhất Chrome Stable đã cài + persistent profile riêng `%LOCALAPPDATA%\ObjectScraper\BrowserProfile`; cấm fallback ngầm sang Chromium bundled hay profile cá nhân; cấm kill toàn bộ Chrome processes | Live `E2E-BROWSER-001` + unit/integration tests |
| `NFR-003` | Reliability & Concurrency | Dedicated single-owner browser command thread; SQLite WAL + `foreign_keys = ON` + `busy_timeout = 5000`; job bị kẹt `RUNNING` khi restart được recovery sang `FAILED` hoặc thông báo rõ; UI không bị block khi scrape | Integration tests |
| `NFR-004` | Portability & Encoding | Python `3.12` (`.venv`), `pathlib.Path`, `encoding="utf-8"` (CSV `utf-8-sig` cho Excel Windows), tương thích Windows PowerShell 5.1 | `python -m pytest` |
| `NFR-005` | Offline Testability | Unit/Contract tests chạy 100% offline trên HTML fixtures & fakes; E2E kiểm thử trên local controlled HTTP server + Chrome Stable thật | Pytest report |

## 4. Business Rules (`BR-*`)
- `BR-001`: Chỉ dùng Chrome Stable thật với persistent profile cấu hình rõ ràng (`%LOCALAPPDATA%\ObjectScraper\BrowserProfile`); tuyệt đối không đọc/sao chép/mở profile cá nhân.
- `BR-002`: Google login là thao tác thủ công của người dùng trong cửa sổ Chrome automation; ứng dụng không bao giờ hỏi/lưu Google password.
- `BR-003`: Mọi URL scrape (kể cả redirect) phải là `http`/`https` và qua SSRF guard (`allow_localhost_for_tests` chỉ bật tường minh trong môi trường test cục bộ).
- `BR-004`: Thuộc tính không tồn tại trong HTML bắt buộc lưu `NULL` / rỗng; không dùng LLM hay suy đoán.
- `BR-005`: Retry/re-scrape cùng canonical URL cập nhật sản phẩm theo `product_key` (không nhân đôi bản ghi sản phẩm ngoài ý muốn) và ghi lịch sử vào `scraping_results`/`job_logs`.
- `BR-006`: Pause/Resume chỉ hiển thị khi đã được triển khai an toàn trên boundary giữa các URL (nếu đang chạy đơn lẻ, chỉ thao tác sau khi item hiện tại hoàn tất hoặc Cancel an toàn).
- `BR-007`: Google Sheets là tùy chọn độc lập; thiếu credentials không được làm gián đoạn scraping, SQLite, Catalog hay CSV/XLSX export.
- `BR-008`: Giới hạn dung lượng raw HTML lưu cache (mặc định tối đa `512 KB`/bản ghi) để tránh phình DB SQLite.

## 5. Critical E2E Scenario
`E2E-BROWSER-001`: Khởi động Dashboard → Browser Settings → xác nhận Profile Name & Path → Launch Chrome thật → xác minh `chrome://version` Profile Path → nhập URL kiểm thử (local controlled HTTP server có redirect) → Start Scraping → xác nhận final URL, job status `COMPLETED`, dữ liệu trong SQLite, Catalog và XLSX export.
