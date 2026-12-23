# Repository Discovery Report

- **Phase**: P00 – Repository Discovery
- **Date**: 2026-12-23
- **Repository Path**: `c:\Users\PC\Project\scratch`
- **Remote Origin**: `https://github.com/DungTran1201/-scratch.git`
- **Branch / HEAD**: `main` @ `66eca91` (`Initial commit`)
- **Working Tree Status**: Clean (không có thay đổi chưa commit)

## 1. Cấu trúc repository hiện tại

| Path | Type | Size / Lines | Ghi chú |
| --- | --- | --- | --- |
| `.git/` | Directory | — | Git metadata, nhánh `main` trỏ `origin/main` |
| `.gitignore` | File | 223 lines | Template Python chuẩn của GitHub (có `.venv`, `.env`, `db.sqlite3`, `.streamlit/secrets.toml`, `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`) |
| `README.md` | File | 1 line (10 bytes) | Chỉ chứa `# -scratch` (chưa có mô tả dự án hoặc newline cuối file) |

Không có mã nguồn (`src/`, `app/`), file cấu hình package (`pyproject.toml`, `requirements.txt`), thư mục kiểm thử (`tests/`), CI/CD (`.github/`), hay tài liệu (`docs/`).

## 2. Kiểm tra Agent Foundation hiện hữu

| Thành phần | Trạng thái | Ghi chú |
| --- | --- | --- |
| `AGENTS.md` | Không tồn tại | Cần tạo mới ở thư mục gốc |
| `.agents/` | Không tồn tại | Cần tạo mới đầy đủ `skills/`, `workflows/`, `references/`, `README.md` |
| `CLAUDE.md` / `.cursorrules` / `.github/copilot-instructions.md` | Không tồn tại | Không có xung đột quy tắc hiện hữu |
| Skills / Workflows sẵn có trong repo | Không tồn tại | Không có rủi ro trùng lặp hoặc ghi đè |

## 3. Khảo sát môi trường thực thi (Host)

| Công cụ / Thành phần | Phiên bản / Trạng thái | Ghi chú |
| --- | --- | --- |
| OS | Windows | Shell mặc định: Windows PowerShell 5.1 |
| Python | `3.14.10` | Phiên bản rất mới; khi thiết lập dự án cần tạo `.venv` và kiểm tra tương thích wheel (đặc biệt `playwright`, `pandas`, `streamlit`, `openpyxl`) |
| Git | `2.51.0.windows.2` | Sẵn sàng |
| GitHub CLI (`gh`) | `2.102.0` | Đã cài đặt |
| Node.js / npx | `v24.18.0` / `11.16.0` | Sẵn sàng (không bắt buộc cho runtime Python) |
| Thư viện Python mục tiêu trong interpreter toàn cục | Chỉ có `sqlite3` (stdlib) | `yaml`, `playwright`, `streamlit`, `bs4`, `pandas`, `openpyxl`, `gspread`, `pytest`, `ruff`, `mypy` chưa được cài đặt |

## 4. Ngôn ngữ, framework & kiến trúc hiện tại

- **Trạng thái**: Greenfield repository (mới khởi tạo từ template GitHub Python).
- **Ngôn ngữ định hướng**: Python (theo `.gitignore` và yêu cầu dự án).
- **Kiến trúc hiện tại**: Chưa có. Mọi thiết kế module cho **Object Scraper Dashboard** sẽ được định hình từ đầu trong Agent Foundation mà không làm thay đổi file nguồn hiện có.
- **Công nghệ định hướng từ bài toán**: Python, Streamlit, Playwright, BeautifulSoup4, SQLite, Pandas, OpenPyXL, Google Sheets API / `gspread`.
- **Công nghệ ngoài phạm vi (không tự ý bổ sung)**: Vector Database, RAG, Multi-Agent System, AI Vision Pipeline.

## 5. Rủi ro & lưu ý phát hiện sớm

1. **Khoảng trống `.gitignore` cho bảo mật & dữ liệu runtime**: `.gitignore` hiện chỉ chặn `db.sqlite3` và `.streamlit/secrets.toml`, chưa chặn:
   - `*.db`, `*.sqlite`, `*.sqlite3`, `*.db-wal`, `*.db-shm`, `*.sqlite3-wal`, `*.sqlite3-shm`
   - File credential Google Cloud/OAuth: `credentials*.json`, `service-account*.json`, `token*.json`, `client_secret*.json`
   - Dữ liệu scraped/xuất file runtime: `data/`, `exports/`, `artifacts/`
   - Không sửa `.gitignore` trong phạm vi Agent Foundation nếu chưa có yêu cầu; thay vào đó ghi thành yêu cầu bắt buộc ở `AGENTS.md` (Security & P01/P03 setup checklist) để bổ sung ngay khi khởi tạo code.
2. **Tương thích Python 3.14**: Một số package data/browser đôi khi có độ trễ phát hành binary wheel trên Python mới nhất; khuyến nghị kiểm tra khả năng cài đặt thực tế hoặc dùng `requires-python = ">=3.11,<3.15"` / `.venv` (ưu tiên 3.12 hoặc 3.13 nếu gặp lỗi wheel trên 3.14).
3. **Tên repository tạm (`-scratch`) & `README.md` sơ khai**: Chưa cập nhật `README.md` trong phase này để tuân thủ nguyên tắc không chỉnh sửa file hiện hữu ngoài phạm vi.
4. **Hành vi Windows PowerShell & Playwright**: Trên Windows, cần lưu ý UTF-8 encoding (`encoding="utf-8"`), `pathlib.Path`, `asyncio` event loop policy (hoặc ưu tiên `playwright.sync_api` trong worker thread riêng thay vì gọi trực tiếp trên main loop của Streamlit).

## 6. Kết luận cho các phase tiếp theo

- Có thể xây dựng toàn bộ `AGENTS.md`, `.agents/`, và `docs/agent-foundation/` hoàn toàn mới mà không gây xung đột hay ghi đè quy tắc hiện hữu.
- Trọng tâm thiết kế: giữ Agent Foundation gọn, thực thi được, gắn chặt với stack **Object Scraper Dashboard** và kiến trúc module rõ ràng (SQLite làm source of truth, scraping chạy tách biệt khỏi Streamlit rerun loop, Google Sheets sync idempotent, export CSV/XLSX an toàn).
