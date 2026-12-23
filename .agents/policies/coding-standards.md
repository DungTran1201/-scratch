# Coding Standards Policy

- **Policy ID**: `POL-CODE-001`
- **Status**: `MANDATORY`
- **Applies To**: `src/object_scraper/`, `tests/`, `scripts/`

## Rules

1. **Python Version & Environment**: Mọi code phải tương thích Python `>=3.11` và chạy trong `.venv`. Cấm dùng `pytest.exe` toàn cục nếu `PATH` trỏ tới bản Python cũ (luôn dùng `python -m pytest`).
2. **Typing & Style**:
   - Mọi hàm/method public và interface biên module **phải** có type hints đầy đủ.
   - Format và lint bắt buộc qua `ruff` (`line-length = 100`, rules `E, F, I, UP, B, SIM, S` theo `pyproject.toml`).
   - Kiểm tra kiểu tĩnh bắt buộc qua `mypy src`.
3. **Cross-Platform & Encoding**:
   - Mọi thao tác đọc/ghi file text/CSV/JSON/YAML/log **phải** chỉ định `encoding="utf-8"` (CSV cho Excel Windows mặc định `utf-8-sig`) và dùng `pathlib.Path`.
   - Cấm hardcode đường dẫn tuyệt đối theo máy cá nhân.
4. **Error Handling**:
   - Cấm `except Exception:` nuốt lỗi âm thầm (`pass` hoặc chỉ trả `None` không log).
   - Mọi lỗi trong scraping, I/O và Google Sheets **phải** được phân loại `transient` vs `permanent`.
5. **Framework-Specific Mandates**:
   - FastAPI + Pydantic v2: không trả ORM entities trực tiếp; CORS đọc từ config; async/WS không block bằng Playwright/SQLite nặng.
   - HTML5/CSS3/Vanilla JS: chỉ dùng `textContent`/DOM API an toàn; cấm `innerHTML`/`outerHTML`/`document.write` với dữ liệu động; zero frontend frameworks/CDN bắt buộc.
   - Pandas `3.x`: cấm chained assignment; xử lý `NaN`/`None` tường minh trước khi serialize JSON/CSV/Sheets.
   - Playwright: dùng `playwright.sync_api` bên trong `workers/`, luôn đóng `page`/`context`/`browser` trong `finally`.
6. **Simplicity**: Cấm thêm abstraction, factory hoặc dependency không phục vụ yêu cầu hiện tại.
7. **Naming**: Code/identifier/filename/YAML key dùng tiếng Anh (`snake_case` cho file/module/hàm, `PascalCase` cho class, `UPPER_SNAKE_CASE` cho hằng số).

## Verification
Chạy thực tế: `ruff check .`, `ruff format --check .`, `mypy src`, `python -m pytest`.
