# User, Browser Profile, Google Sheets & Operations Guide – V0.1

- **Document ID**: `OPS-USR-001`
- **Status**: `CURRENT` (FastAPI + Pure HTML5/CSS3/Vanilla JS)
- **Date**: `2026-12-23`
- **Owner**: `R10` (Technical Writer)

## 1. Installation & Startup (Windows PowerShell 5.1)
1. Đảm bảo đã cài **Google Chrome Stable** và **Python 3.12**.
2. Chạy `.\setup.bat` để chuẩn bị `.venv`, `%LOCALAPPDATA%\ObjectScraper\BrowserProfile`, và sao chép `.env.example` → `.env`.
3. Khởi chạy FastAPI server:
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn object_scraper.main:app --host 127.0.0.1 --port 8000
   ```
4. Mở trình duyệt tại `http://127.0.0.1:8000/` (Dashboard) hoặc `http://127.0.0.1:8000/docs` (OpenAPI Swagger UI).

## 2. Environment Configuration (`.env`)
- `API_HOST=127.0.0.1`, `API_PORT=8000`, `CORS_ORIGINS=http://127.0.0.1:8000,http://localhost:8000`.
- `SCRAPER_BROWSER_PROFILE_DIR=%LOCALAPPDATA%\ObjectScraper\BrowserProfile` (profile automation cô lập).
- `SCRAPER_HEADLESS=false` (hiển thị cửa sổ Google Chrome thật để quan sát trực tiếp).
- `SCRAPER_ALLOW_LOCALHOST_FOR_TESTS=false` (luôn giữ `false` khi chạy thực tế để chặn SSRF).
- `CHROME_EXECUTABLE_PATH=` (để trống để tự phát hiện Google Chrome Stable qua đường dẫn chuẩn/Registry).
- `GOOGLE_CREDENTIALS_PATH=` (tùy chọn — bỏ trống nếu chưa dùng Google Sheets).

## 3. Browser Profile Setup Guide (Isolated Sandboxed Google Chrome Stable)
1. Mở trang **Browser Settings** (`/pages/browser-settings.html`).
2. Nhấn **Detect Chrome** & **Initialize Profile** để xác nhận executable và thư mục cô lập.
3. Nhấn **Launch Chrome** — cửa sổ Google Chrome Stable thật sẽ mở ra với **Chromium Sandbox được bật** (`chromium_sandbox=True`, tuyệt đối cấm `--no-sandbox`).
4. Nhấn **Verify Profile** để xác nhận Profile Path (`...\ObjectScraper\BrowserProfile\Default`) và `Sandbox Status: Enabled` từ `chrome://version`.
5. Xác nhận **Profile Ownership** hiển thị `OWNED_BY_APPLICATION` (`External Lock Conflict: No`). Không xóa lock file thủ công khi Chrome đang mở.
6. Nếu cần truy cập trang yêu cầu đăng nhập Google, hãy **đăng nhập thủ công một lần** trong cửa sổ Chrome automation này. **Không** nhập Google password vào Dashboard.
7. Cookies và local storage được giữ persistent qua các lần khởi động lại. Ứng dụng **tuyệt đối không** đọc/sao chép/sửa profile Chrome cá nhân.
8. **Nếu Google vẫn từ chối đăng nhập** (`"This browser or app may not be secure"`): Playwright automation vẫn để lộ `navigator.webdriver = true` và `--remote-debugging-pipe`. Khi chỉ cần đồng bộ **Google Sheets**, hãy dùng **Service Account** hoặc **Google OAuth 2.0 Desktop Application Flow** (mở trình duyệt hệ thống + callback localhost) thay vì đăng nhập Google trong Chrome automation.

## 4. Scraping & Product Catalog User Guide
- **Scraping Manager** (`/pages/scraping.html`): dán 1 hoặc nhiều URL `http`/`https` (mỗi dòng 1 URL) → **Start Scraping Job**. Theo dõi realtime qua WebSocket `/ws/events` (tự động fallback REST polling 3s nếu WS mất kết nối), kiểm tra `Initial URL → Final URL`, **Cancel** (có confirmation modal), **Retry Transient** hoặc **Retry All Failed** (có confirmation modal). *(Không hiển thị nút Pause/Resume vì backend chưa triển khai checkpoint tạm dừng an toàn.)*
- **Product Catalog** (`/pages/products.html`): tìm kiếm, lọc theo category/status, sắp xếp, phân trang, xem chi tiết 9 thuộc tính kèm nguồn trích xuất (`json_ld`, `opengraph`, `html_table`, ...), xem ảnh preview, retry URL, xóa sản phẩm (có xác nhận), và xuất **CSV/XLSX/Images CSV** (giữ tiếng Việt UTF-8, chặn formula injection).
- **Dashboard** (`/pages/dashboard.html`): KPIs thời gian thực, Browser Profile Status, biểu đồ cột offline (Canvas 2D), Quick Scrape, Recent Activities.
- **System Logs** (`/pages/logs.html`): lọc logs đã redact theo level và job ID.

## 5. Google Sheets Configuration (Optional)
1. Tạo Service Account trên Google Cloud Console, bật Google Sheets API, tải JSON key **bên ngoài repo Git**.
2. Share quyền **Editor** cho email Service Account trên spreadsheet đích.
3. Trong trang **Google Sheets** (`/pages/integrations.html`), nhập đường dẫn file JSON, Spreadsheet ID, Worksheet Name → **Save Configuration** → **Test Connection** → **Sync Now** (hoặc **Force Full Resync** có xác nhận).
4. Thiếu credentials **không** ảnh hưởng scraping, SQLite, Product Catalog hay xuất CSV/XLSX.

## 6. Troubleshooting Guide
| Vấn đề | Nguyên nhân | Cách khắc phục |
| --- | --- | --- |
| `ChromeNotFound` | Không thấy Chrome Stable | Cài Google Chrome Stable hoặc đặt `CHROME_EXECUTABLE_PATH` trong `.env`. |
| `Locked` (`LOCKED_BY_EXTERNAL_PROCESS`) | Tiến trình Chrome bên ngoài đang giữ `BrowserProfile` | Đóng cửa sổ Chrome bên ngoài đang dùng profile automation rồi thử lại (app không xóa lock file hay kill Chrome). |
| Cảnh báo `--no-sandbox` | Launch cũ không bật sandbox | Cập nhật code lên bản có `chromium_sandbox=True`; không dùng cờ tắt sandbox. |
| Google Sign-in từ chối trình duyệt | Phát hiện Playwright automation mode (`navigator.webdriver`) dù đã bật sandbox | Kiểm tra thủ công sau khi bật sandbox; với Google Sheets API nên dùng Service Account hoặc OAuth 2.0 Desktop Flow trên trình duyệt hệ thống. |
| URL bị từ chối (`400`) | SSRF / scheme không hợp lệ | Chỉ nhập URL `http`/`https` công khai. |
| `BLOCKED` / CAPTCHA | Website bật xác thực bot / HTTP `403` | Dừng thu thập hoặc xử lý thủ công; không cố vượt CAPTCHA. |
| Google Sheets HTTP `403` | Chưa share spreadsheet cho email Service Account | Share quyền Editor đúng email Service Account. |
| Chạy nhầm `pytest` Python 3.8 | `pytest.exe` toàn cục trên PATH | Luôn chạy `.\.venv\Scripts\python.exe -m pytest`. |
