# Project Constraints – Object Scraper Dashboard

- **Document ID**: `FND-CON-001`
- **Status**: `ACTIVE`
- **Date**: 2026-12-23

## 1. Ràng buộc công nghệ

- Bắt buộc bám stack đã phê duyệt (`ADR-0004`): **Frontend** HTML5 + CSS3 + Vanilla JS (zero React/Vue/Angular/Next.js/Streamlit), **Backend** Python `3.12` + FastAPI + Uvicorn + Pydantic v2 + SQLAlchemy 2.x + SQLite (WAL), Playwright (`playwright.sync_api`) + Google Chrome Stable, BeautifulSoup4 + `lxml`, Pandas, OpenPyXL, Google Sheets API / `gspread` + `google-auth`, Pytest + HTTPX + Ruff + Mypy + Bandit, Mermaid, YAML/TOML.
- Kiến trúc bắt buộc: **Modular Monolith + Layered Architecture + Frontend/Backend Separation** (`frontend/` + `src/object_scraper/{api,application,domain,infrastructure,workers,monitoring,config,common}`).
- Không tự ý bổ sung Microservices, message broker ngoài, Vector DB, RAG, Multi-Agent Infrastructure, hay AI Vision Pipeline.

## 2. Ràng buộc môi trường thực thi

- Host hiện tại: Windows PowerShell 5.1, Python `3.14.10`.
- Phát hiện `pytest.exe` toàn cục trỏ về Python 3.8 → bắt buộc dùng `.venv` (Python `>=3.11`) và `python -m pytest`.
- Cần kiểm tra thực tế binary wheels trên Python `3.14.10` khi cài dependencies ở P04; fallback được phép là `.venv` Python `3.12` hoặc `3.13`.
- Mọi thao tác đường dẫn/text phải dùng `pathlib.Path` và `encoding="utf-8"`.

## 3. Ràng buộc bảo mật & tuân thủ

- Tôn trọng `robots.txt` mặc định, áp dụng rate limit/delay; **không** bypass CAPTCHA, anti-bot challenge, paywall hay access control.
- Cấm commit credentials, API keys, OAuth tokens, `.env`, cookies, `BrowserProfile/`, DB SQLite runtime, logs, và exports.
- Bảo vệ chống SSRF, XSS (không render raw HTML scraped), SQL injection (parameterized `?`), CSV/XLSX/Sheets formula injection, và path traversal.

## 4. Ràng buộc quản trị & quy trình

- Môi trường chỉ có một AI Coding Agent thực thi tại một thời điểm (stage-based role switching); không tuyên bố tồn tại nhiều agent độc lập.
- Software Engineer không được tự phê duyệt Acceptance cuối cùng cho code của mình.
- Người dùng (R02 – Product Owner) giữ quyền phê duyệt cuối cùng đối với yêu cầu, phạm vi, thay đổi kiến trúc lớn, ngưỡng chất lượng, và nghiệm thu phát hành.
- Không tự ý đặt ngày deadline không có căn cứ khi chưa có xác nhận từ người dùng.
