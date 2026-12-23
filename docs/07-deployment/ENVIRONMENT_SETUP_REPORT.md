# Environment Setup Report – Object Scraper Dashboard

- **Document ID**: `OPS-ENV-001`
- **Date**: `2026-12-23`
- **Status**: `VERIFIED`
- **Owner**: `R06` / `R10`
- **Repository**: `c:\Users\PC\Project\scratch`

> **Cập nhật kiến trúc (`ADR-0004`, `2026-12-23`)**: Đã gỡ bỏ hoàn toàn `streamlit` khỏi `.venv` (xác minh `streamlit_installed: False`), cài bổ sung `fastapi 0.168.4`, `uvicorn 0.58.0`, `websockets 16.1.1`, `pydantic 2.14.4`, `sqlalchemy 2.1.10`, `httpx 0.29.0` trong `.venv` (Python `3.12.9`), `pip check` pass (`No broken requirements found.`). Nội dung bên dưới giữ lại làm nhật ký thiết lập ban đầu.
>
> Báo cáo này chỉ ghi nhận các thành phần đã được **kiểm chứng executable và kết quả thực tế** trong phiên thiết lập. Không triển khai chức năng ứng dụng trong nhiệm vụ này.

## 1. Khảo sát & tệp môi trường đã tạo/cập nhật

Khi bắt đầu khảo sát, `setup.bat`, `requirements-dev.txt`, `.vscode/extensions.json`, `.vscode/settings.json` và `.env` **chưa tồn tại**; `requirements.txt` đã có nhưng thiếu `lxml` và `bandit` so với baseline mới. Đã thực hiện:

| Tệp | Hành động | Mục đích |
| --- | --- | --- |
| [setup.bat](../../setup.bat) | Tạo mới & chạy thực tế | Kiểm tra `py -3.12`, tạo `.venv`, cài runtime + dev deps **chỉ trong `.venv`**, chạy `pip check`, tạo profile trình duyệt cô lập, cài Playwright Chromium, copy `.env.example` → `.env` |
| [requirements.txt](../../requirements.txt) | Cập nhật | Chứa runtime deps sạch, bổ sung `lxml>=5.2,<7.0` |
| [requirements-dev.txt](../../requirements-dev.txt) | Tạo mới | Chứa dev/QA deps (`pytest`, `pytest-cov`, `ruff`, `mypy`, `bandit`) |
| [pyproject.toml](../../pyproject.toml) | Cập nhật đồng bộ | Bổ sung `lxml` (runtime) và `bandit` (`dev` extras) |
| [.env.example](../../.env.example) & `.env` | Cập nhật / Tạo local | Bổ sung `SCRAPER_BROWSER_PROFILE_DIR=%LOCALAPPDATA%\ObjectScraper\BrowserProfile` (`.env` đã gitignore) |
| [.gitignore](../../.gitignore) | Cập nhật | Bổ sung `BrowserProfile/`, `browser_profile/`, `ms-playwright/` bên cạnh rule bảo vệ `.venv`, `.env`, secrets, DB và logs |
| [.vscode/extensions.json](../../.vscode/extensions.json) | Tạo mới | Khai báo `11` extension khuyến nghị cho stack |
| [.vscode/settings.json](../../.vscode/settings.json) | Tạo mới | Trỏ Python interpreter, `ruff`, `mypy`, và `pytest` về `.venv\Scripts\` |

Không tự ý cài Node.js, Java, Docker, Chrome Developer hay database server.

## 2. Installed Tools & Versions

| Công cụ | Đường dẫn / Nguồn | Phiên bản xác minh | Ghi chú |
| --- | --- | --- | --- |
| OS | Windows 10 (Win32NT) | `10.0.19045.0` | Shell: PowerShell 5.1 / cmd.exe |
| Python (`.venv`) | `.\.venv\Scripts\python.exe` | `Python 3.12.9` | Tạo bằng `py -3.12 -m venv .venv`; **không** cài package vào global Python |
| `pip` / `setuptools` / `wheel` (`.venv`) | `.venv` | `26.3.1` / `84.2.1` / `0.48.0` | Đã nâng cấp trong `.venv` |
| SQLite (stdlib) | `sqlite3` trong Python `3.12.9` | `3.45.3` | Không cài DB server ngoài |
| Git | `git` | `2.51.0.windows.2` | Sẵn có trên host |
| GitHub CLI | `gh` | `2.102.0` | Sẵn có trên host |
| `uv` / `winget` | Host | Đã có sẵn | Không dùng để thay đổi global Python |
| VS Code | `C:\Users\PC\AppData\Local\Programs\Microsoft VS Code\bin\code.cmd` | `1.149.0` | `x64` |
| Antigravity CLI | `C:\Users\PC\AppData\Local\agy\bin\agy.EXE` | `1.5.16` | Sẵn có trên host |
| Các bản Python khác trên host | `3.14` (default `py`), `3.9`, `3.8`, `Astral/CPython3.12.13` | Không chỉnh sửa | Lưu ý `pytest.exe` trên PATH toàn cục trỏ về Python 3.8 — luôn chạy bằng `.\.venv\Scripts\python.exe -m pytest` |

## 3. Installed Libraries (trong `.venv` – Python 3.12.9)

| Package | Phiên bản | Import xác minh | Nhóm |
| --- | --- | --- | --- |
| `streamlit` | `1.69.0` | `import streamlit` (`OK`) | Runtime |
| `playwright` | `1.66.1` | `import playwright.sync_api` (`OK`) | Runtime |
| `beautifulsoup4` | `4.15.0` | `import bs4` (`OK`) | Runtime |
| `lxml` | `6.2.1` | `import lxml.etree` (`OK`) | Runtime |
| `pandas` | `3.1.2` | `import pandas` (`OK`) | Runtime |
| `openpyxl` | `3.1.5` | `import openpyxl` (`OK`) | Runtime |
| `gspread` | `6.2.1` | `import gspread` (`OK`) | Runtime |
| `google-auth` | `2.63.7` | `import google.auth` (`OK`) | Runtime |
| `pyyaml` | `6.0.5` | `import yaml` (`OK`) | Runtime |
| `pytest` | `9.2.0` | `import pytest` (`OK`) | Dev / QA |
| `pytest-cov` | `7.1.0` | `import pytest_cov` (`OK`) | Dev / QA |
| `ruff` | `0.17.8` | `import ruff` (`OK`) | Dev / QA |
| `mypy` | `2.5.0` | `import mypy` (`OK`, `compiled: yes`) | Dev / QA |
| `bandit` | `1.9.4` | `import bandit` (`OK`) | Dev / Security |

Đã xác nhận CLI executables trong `.venv\Scripts\`:
- `python.exe -m pytest --version` → `pytest 9.2.0`
- `ruff.exe --version` → `ruff 0.17.8`
- `mypy.exe --version` → `mypy 2.5.0 (compiled: yes)`
- `bandit.exe --version` → `bandit 1.9.4` (Python `3.12.9`)
- `streamlit.exe --version` → `Streamlit, version 1.69.0`
- `playwright.exe --version` → `Version 1.66.1`

Kiểm chứng không làm bẩn global Python `3.12`:
`GLOBAL_312_INSTALLED: {'streamlit': False, 'playwright': False, 'bs4': False, 'lxml': False, 'pandas': False, 'openpyxl': False, 'gspread': False, 'bandit': False}`.

## 4. IDE Extensions (VS Code `1.149.0`)

| Extension ID | Phiên bản | Trạng thái |
| --- | --- | --- |
| `ms-python.python` | `2026.10.0` | Có sẵn |
| `ms-python.vscode-pylance` | `2026.4.1` | Có sẵn |
| `ms-python.debugpy` | `2026.6.0` | Có sẵn |
| `mechatroner.rainbow-csv` | `3.24.1` | Có sẵn |
| `ms-vscode.powershell` | `2025.4.0` | Có sẵn |
| `charliermarsh.ruff` | `2026.102.0` | **Mới cài** (`EXIT=0`) |
| `ms-python.mypy-type-checker` | `2026.8.0` | **Mới cài** (`EXIT=0`) |
| `redhat.vscode-yaml` | `2.0.0` | **Mới cài** (`EXIT=0`) |
| `tamasfe.even-better-toml` | `0.21.2` | **Mới cài** (`EXIT=0`) |
| `bierner.markdown-mermaid` | `1.32.1` | **Mới cài** (`EXIT=0`) |
| `qwtel.sqlite-viewer` | `26.9.1` | **Mới cài** (`EXIT=0`) |

## 5. Browser Configuration (Playwright-managed Chromium Isolation)

- **Chromium Executable**: `C:\Users\PC\AppData\Local\ms-playwright\chromium-1260\chrome-win64\chrome.exe` (`EXISTS: True`, version `161.0.8219.4`).
- **Auxiliary binaries tải kèm bởi Playwright**: `ffmpeg-1013`, `chromium_headless_shell-1260`, `winldd-1007`.
- **Isolated Browser Profile**: `C:\Users\PC\AppData\Local\ObjectScraper\BrowserProfile` (`EXISTS: True`).
- **Cô lập an toàn**: không đọc, không sao chép và không chỉnh sửa profile Chrome cá nhân của người dùng; không tự đăng nhập Google hay thu thập credentials.

## 6. Validation Results

| Hạng mục | Lệnh / Phương pháp | Kết quả |
| --- | --- | --- |
| Phiên bản Python trong `.venv` | `.\.venv\Scripts\python.exe -c "import sys; ..."` | **PASS** (`Python 3.12.9`, `PREFIX: C:\Users\PC\Project\scratch\.venv`) |
| Tính nhất quán dependencies | `.\.venv\Scripts\python.exe -m pip check` | **PASS** (`No broken requirements found.`) |
| Import toàn bộ 14 packages + `sqlite3` | Python import + `importlib.metadata.version` | **PASS** (`14/14` + `sqlite3 3.45.3`) |
| Playwright Chromium launch (headless) | `p.chromium.launch(headless=True)` + `set_content` | **PASS** (`LAUNCH_OK: Object Scraper Ready`, `161.0.8219.4`) |
| Playwright persistent isolated profile | `launch_persistent_context(user_data_dir=profile_dir, headless=True)` | **PASS** (`PERSISTENT_PROFILE_OK: Profile OK`) |
| Không ô nhiễm global Python `3.12` | Kiểm tra `find_spec` ngoài `.venv` | **PASS** (toàn bộ `False`) |
| VS Code recommended extensions | `code --list-extensions --show-versions` | **PASS** (`11/11` present) |
| `.gitignore` protection | `git check-ignore -v` trên 11 đường dẫn nhạy cảm | **PASS** (`11/11` bị chặn: `.venv`, `.env`, `.streamlit/secrets.toml`, `credentials.json`, `service-account.json`, `token.json`, `data/object_scraper.db`, `data/object_scraper.db-wal`, `logs/app.log`, `BrowserProfile/Default/Cookies`, `storage_state.json`) |
| `git status -s` | Kiểm tra working tree | **PASS** (không có `.venv`, `.env`, DB, logs, hoặc BrowserProfile bị tracked/untracked) |

## 7. Installation Failures & Warnings

- **Installation Failures**: **Không có** (`setup.bat` và cả 6 lệnh cài VS Code extension đều thoát mã `0`).
- **Warnings ghi nhận (không ảnh hưởng hoạt động)**:
  - `code --install-extension` phát cảnh báo Node `[DEP0169] DeprecationWarning: url.parse()` từ chính runtime CLI của VS Code (không ảnh hưởng việc cài extension).
  - Trong `task-311`, phần đầu log của `setup.bat` bị rút gọn bởi giới hạn output nhưng kết thúc với `[DONE] Environment setup completed cleanly in .venv.` và toàn bộ bước kiểm định trực tiếp sau đó đều `PASS`.

## 8. Remaining Manual Actions

1. **Cấu hình Google Sheets (chỉ khi cần dùng tính năng đồng bộ Sheets)**: đặt file Service Account / OAuth JSON bên ngoài repo (hoặc path đã gitignore), điền `GOOGLE_CREDENTIALS_PATH` và `GOOGLE_SHEETS_DEFAULT_SPREADSHEET_ID` trong `.env`.
2. **Đăng nhập thủ công vào profile trình duyệt cô lập (nếu cần truy cập trang yêu cầu phiên)**: tự mở Chromium với `--user-data-dir="%LOCALAPPDATA%\ObjectScraper\BrowserProfile"` và đăng nhập thủ công. Không dùng profile Chrome cá nhân.
3. **Kích hoạt `.venv` khi phát triển**: trên PowerShell chạy `.\.venv\Scripts\Activate.ps1`, hoặc gọi thẳng `.\.venv\Scripts\python.exe -m pytest` (tránh gọi `pytest.exe` toàn cục của Python 3.8).
4. **Quyết định của Product Owner (`R02`)**: phê duyệt phạm vi, `SRS.md`, ngưỡng `PROPOSED` (`DEC-004`), và xác nhận thời điểm bắt đầu triển khai mã nguồn (P04 / Wave 1).
