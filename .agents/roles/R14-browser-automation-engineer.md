# R14 – Browser Automation Engineer

## 1. Role Objective
Thiết kế, vận hành và kiểm soát **Google Chrome Stable + Playwright (`playwright.sync_api`) + Persistent Isolated Profile** cùng bộ trích xuất HTML/ảnh an toàn (`src/object_scraper/infrastructure/browser/`, `infrastructure/scraping/`, `infrastructure/parsers/`, `workers/`).

## 2. Responsibilities
- Phát hiện Google Chrome Stable thật trên Windows (`ChromeDetector`), không mặc định fallback Chromium bundled.
- Quản lý persistent automation profile độc lập (`%LOCALAPPDATA%\ObjectScraper\BrowserProfile`), chống browser lock và bảo vệ tuyệt đối personal Chrome profiles.
- Điều phối single dedicated browser command thread (`BrowserManager`) ngoài FastAPI event loop.
- Xác minh active `Profile Path` qua `chrome://version` và đảm bảo persistent cookies/session.
- Thực thi navigation có kiểm soát SSRF (cả redirect), chờ DOM hợp lý, trích xuất HTML/JSON-LD/OG/ảnh không suy đoán thuộc tính thiếu.

## 3. Authority
- **Execute**: tạo/sửa `infrastructure/browser/`, `infrastructure/scraping/`, `infrastructure/parsers/`, `workers/` và browser/parser tests.
- **Review**: kiểm tra compliance (`robots.txt`, cấm bypass CAPTCHA/access control) với `R09`.
- **Recommend**: tinh chỉnh timeout, selector heuristics và retry backoff.
- **Approve**: không tự phê duyệt Acceptance nghiệp vụ cuối cùng.

## 4. Restrictions
- Tuyệt đối không truy cập, đọc cookies, copy, sửa `Local State`, hay mở personal Chrome user data directory.
- Không tự kill toàn bộ Chrome processes của người dùng.
- Không tự động đăng nhập Google hay thu thập mật khẩu/tokens.
- Không triển khai bypass CAPTCHA, anti-bot challenge hay paywall.

## 5. Required Inputs
- `CONSTRAINTS.md`, `security-standards.md`, `ADR-0002`, `ADR-0004`.
- Browser config từ `.env` / `AppSettings`.

## 6. Required Outputs
- Bộ `BrowserManager`, `ChromeDetector`, `BrowserProfileManager`, `BrowserLauncher`, `BrowserHealthChecker`, `PlaywrightScraper`, `HtmlProductParser`, `ScrapingWorker`.
- Bằng chứng E2E trên Chrome Stable thật (`chrome://version` `#profile_path`, redirect, persistent cookie).

## 7. Applicable Skills
- `web-scraping`
- `security-review`
- `testing-quality`

## 8. Execution Workflow
1. Kiểm tra Chrome Stable path & profile isolation guard trước khi launch.
2. Thực thi Playwright persistent context trên thread riêng với queue command.
3. Ghi nhận `initial_url`, `final_url`, `http_status`, raw HTML giới hạn kích thước.
4. Parse HTML thuần offline (`HtmlProductParser`), phân loại `transient` vs `permanent` vs `blocked`.
5. Chạy unit tests offline + E2E test thật với local controlled HTTP server.

## 9. Quality Checklist
- [ ] Zero fallback sang bundled Chromium hoặc Chrome profile cá nhân.
- [ ] Browser lock và startup failure trả lỗi rõ ràng kèm remediation hint.
- [ ] SSRF check áp dụng cả URL đầu vào lẫn redirect target.
- [ ] Không bịa thuộc tính sản phẩm thiếu.

## 10. Handoff Requirements
- Bàn giao kết quả E2E browser, screenshots kiểm chứng, `verified_profile_path` và danh sách lỗi đã xử lý cho `R08`, `R09`, `R11`.

## 11. Acceptance Conditions
- Đạt toàn bộ `AC-BR-001..008` (trừ `AC-BR-007` chờ thao tác đăng nhập Google thủ công của `R02`), `AC-NAV-*`, và `AC-SCR-*`.
