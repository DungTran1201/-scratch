# Deployment & Runbook Guide – V0.1

- **Document ID**: `OPS-001`
- **Status**: `CURRENT` (cập nhật theo [ADR-0004](../03-architecture/adrs/ADR-0004-fastapi-html-frontend-migration.md))
- **Owner**: `R10` (Technical Writer)

## 1. Environment Setup (Windows PowerShell 5.1)

> **Cảnh báo PATH**: Máy hiện có `pytest.exe` thuộc Python 3.8. Luôn chạy qua `.venv\Scripts\python.exe` (Python `3.12.9`).

```powershell
.\setup.bat
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
```

## 2. Configuration Reference (`.env.example`)
Xem mẫu tại [`.env.example`](../../.env.example). Không bao giờ commit `.env`, `credentials*.json`, `token*.json`, DB SQLite, logs, hoặc `BrowserProfile/`.

## 3. Run & Quality Check Commands
```powershell
# Khởi chạy FastAPI server (REST + WebSocket + HTML5/CSS3/Vanilla JS Frontend)
.\.venv\Scripts\python.exe -m uvicorn object_scraper.main:app --host 127.0.0.1 --port 8000

# Kiểm tra tĩnh, bảo mật và toàn bộ pytest (gồm real Chrome Stable E2E)
.\.venv\Scripts\ruff.exe check src tests
.\.venv\Scripts\ruff.exe format --check src tests
.\.venv\Scripts\mypy.exe src
.\.venv\Scripts\bandit.exe -r src -ll
.\.venv\Scripts\python.exe -m pytest -v
```

## 4. Runbook (Sự cố thường gặp)
| Sự cố | Chẩn đoán & Xử lý |
| --- | --- |
| Job kẹt ở `RUNNING` sau restart | Startup recovery tự chuyển sang `FAILED`; kiểm tra logs và dùng Retry. |
| SQLite `database is locked` | Kiểm tra không có tiến trình khác giữ file DB; xác nhận `WAL` & `busy_timeout = 5000`. |
| Google Sheets HTTP `429` / `403` | `429`: chờ backoff tự động; `403`: share quyền Editor cho email Service Account. |
| Website trả CAPTCHA / `403` | Worker đánh dấu `BLOCKED` và dừng; không tìm cách bypass CAPTCHA. |
| `Locked` BrowserProfile | Đóng cửa sổ Chrome đang dùng `%LOCALAPPDATA%\ObjectScraper\BrowserProfile` rồi thử lại (app không kill Chrome cá nhân). |
| Backup SQLite | Dùng `sqlite3.Connection.backup()` (không copy nóng file DB khi đang chạy WAL). |
