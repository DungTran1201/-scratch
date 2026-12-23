# ADR-0002: Dedicated Single-Owner Browser Command Thread

- **ADR ID**: `ADR-0002`
- **Status**: `ACCEPTED`
- **Date**: `2026-12-23`
- **Owner**: `R04` (Solution Architect)
- **Related Requirements**: `FR-001`, `FR-003`, `FR-005`, `NFR-003`

## 1. Context
Trong Python, `playwright.sync_api` gắn với duy nhất **một OS thread/greenlet**. FastAPI xử lý nhiều HTTP/WebSocket request song song, đồng thời scraping jobs cũng cần chạy nền không block API. Nếu nhiều thread cùng chạm `BrowserContext`, Playwright sẽ lỗi `greenlet.error`, deadlock hoặc mở nhiều instance tranh chấp lock trên `%LOCALAPPDATA%\ObjectScraper\BrowserProfile`.

## 2. Decision
Xây dựng `BrowserManager` sở hữu **duy nhất một daemon background thread** chạy command queue (`queue.Queue`):
- Mọi lệnh `LAUNCH`, `CLOSE`, `HEALTH_CHECK`, `VERIFY_CHROME_VERSION`, `SCRAPE_URL`, `OPEN_URL`, `SHUTDOWN` đều đi qua thread sở hữu duy nhất này.
- Một `BrowserSession` duy nhất nắm giữ `BrowserContext` cho toàn bộ ứng dụng.
- Các scraping jobs chạy ở `workers/scraping_worker.py` gửi lệnh điều hướng/lấy HTML qua `BrowserManager` nên không bao giờ tạo nhiều Chrome instance trùng User Data Directory.

## 3. Alternatives Considered
| Option | Pros | Cons | Rejection Rationale |
| --- | --- | --- | --- |
| Gọi Playwright trực tiếp trên FastAPI request thread | Code ngắn | Block API/event loop, lỗi greenlet, deadlock khi polling status | Vi phạm `NFR-003` |
| Mỗi job mở một `BrowserContext` riêng | Độc lập | Đụng lock persistent `user_data_dir`, mở nhiều cửa sổ Chrome | Vi phạm Browser Lifecycle M02 |

## 4. Consequences
- **Positive**: Thread-safe tuyệt đối, tái sử dụng đúng một phiên Chrome persistent, kèm non-blocking cached `_last_health` snapshot giúp `/api/v1/browser/status` trả `<1ms` ngay cả khi owner thread đang điều hướng (loại bỏ deadlock đã bắt được ở `E2E-BROWSER-001`).
- **Negative / Trade-offs**: Các thao tác navigation trên cùng một persistent browser được tuần tự hóa (phù hợp MVP V0.1 single-machine).
