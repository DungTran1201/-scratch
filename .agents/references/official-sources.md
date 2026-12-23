# Official Sources & Vetted References

Danh mục nguồn chính thức đã được xác minh cho dự án **Object Scraper Dashboard** (cập nhật: `2026-12-23`, theo kiến trúc FastAPI + HTML5/CSS3/Vanilla JS tại [ADR-0004](../../docs/03-architecture/adrs/ADR-0004-fastapi-html-frontend-migration.md)).

> Mọi file tải về từ upstream đều nằm trong `.agents/references/upstream/` và được ghi provenance đầy đủ tại `.agents/references/upstream/PROVENANCE.md`. Không có mã thực thi (`.py`, `.sh`, `.js`) nào từ bên ngoài được tải về hoặc chạy.

## 1. Standards & Agent Specifications

| Thành phần | Nguồn chính thức | License | Phiên bản / Commit đã xác minh | Vai trò |
| --- | --- | --- | --- | --- |
| Agent Skills Specification | https://agentskills.io / https://github.com/agentskills/agentskills | Apache-2.0 | `main` @ `83021e2be457a9b6679148719c1f6074f0ad975e` | Chuẩn cấu trúc thư mục và YAML frontmatter của `SKILL.md` |
| AGENTS.md Specification | https://agents.md / https://github.com/agentsmd/agents.md | MIT | `main` @ `d001185d792eb6402a58e4cbef1c228b309ec25d` | Chuẩn file điều phối gốc `AGENTS.md` |

## 2. Core Runtime & Technology Documentation

| Công nghệ | Tài liệu chính thức | Repository | Phiên bản `.venv` (2026-12-23) | `requires-python` | License |
| --- | --- | --- | --- | --- | --- |
| Python & `sqlite3` | https://docs.python.org/3/library/sqlite3.html | https://github.com/python/cpython | `3.12.9` (`.venv`) / `3.14.10` (host) | `>=3.11` | PSF |
| FastAPI | https://fastapi.tiangolo.com/ | https://github.com/fastapi/fastapi | `0.168.4` | `>=3.9` | MIT |
| Uvicorn | https://www.uvicorn.org/ | https://github.com/encode/uvicorn | `0.58.0` | `>=3.9` | BSD-3-Clause |
| WebSockets | https://websockets.readthedocs.io/ | https://github.com/python-websockets/websockets | `16.1.1` | `>=3.9` | BSD-3-Clause |
| Pydantic v2 | https://docs.pydantic.dev/ | https://github.com/pydantic/pydantic | `2.14.4` | `>=3.9` | MIT |
| SQLAlchemy 2.x | https://docs.sqlalchemy.org/ | https://github.com/sqlalchemy/sqlalchemy | `2.1.10` | `>=3.10` | MIT |
| HTML5 / CSS3 / Fetch / WebSocket | https://developer.mozilla.org/docs/Web/API | W3C / WHATWG / MDN | Native browser standard | — | — |
| Playwright for Python | https://playwright.dev/python/docs/intro | https://github.com/microsoft/playwright-python | `1.66.1` | `>=3.10` | Apache-2.0 |
| BeautifulSoup4 | https://www.crummy.com/software/BeautifulSoup/bs4/doc/ | Launchpad / PyPI `beautifulsoup4` | `4.15.0` | `>=3.7.0` | MIT |
| pandas | https://pandas.pydata.org/docs/ | https://github.com/pandas-dev/pandas | `3.1.2` | `>=3.11` | BSD-3-Clause |
| openpyxl | https://openpyxl.readthedocs.io/ | PyPI `openpyxl` | `3.1.5` | `>=3.8` | MIT |
| gspread | https://docs.gspread.org/ | https://github.com/burnash/gspread | `6.2.1` | `>=3.8` | MIT |
| google-auth | https://googleapis.dev/python/google-auth/latest/ | https://github.com/googleapis/google-auth-library-python | `2.63.7` | `>=3.10` | Apache-2.0 |
| Google Sheets API v4 | https://developers.google.com/sheets/api/quickstart/python | https://github.com/googleworkspace/python-samples | v4 | — | Apache-2.0 |

## 3. Quality, Security & Tooling Documentation

| Công cụ / Chuẩn | Tài liệu chính thức | Phiên bản `.venv` (2026-12-23) | License | Vai trò |
| --- | --- | --- | --- | --- |
| pytest | https://docs.pytest.org/ | `9.2.0` | MIT | Unit, integration, contract, E2E testing |
| HTTPX | https://www.python-httpx.org/ | `0.29.0` | BSD-3-Clause | FastAPI `TestClient` & HTTP smoke checks |
| Ruff | https://docs.astral.sh/ruff/ | `0.17.8` | MIT | Linting & formatting |
| mypy | https://mypy.readthedocs.io/ | `2.5.0` | MIT | Static type checking |
| Bandit | https://bandit.readthedocs.io/ | `1.9.4` | Apache-2.0 | Security static analysis |
| PyYAML | https://pyyaml.org/wiki/PyYAMLDocumentation | `6.0.5` | MIT | Đọc/kiểm tra workflow YAML |
| Diátaxis | https://diataxis.fr/ | — | — | Khung cấu trúc tài liệu kỹ thuật |
| OWASP CSV Injection | https://owasp.org/www-community/attacks/CSV_Injection | — | CC BY-SA 4.0 | Phòng chống formula injection khi xuất CSV/XLSX |
| RFC 9309 (robots.txt) | https://www.rfc-editor.org/rfc/rfc9309 | — | IETF | Tuân thủ quy tắc thu thập dữ liệu web |

## 4. Upstream Agent Skills Repositories (Active)

| Repository | License | Trạng thái | Ghi chú |
| --- | --- | --- | --- |
| `anthropics/skills` (`skills/webapp-testing`) | Apache-2.0 | Đã tải `SKILL.md` + `LICENSE.txt` (không tải scripts) | Mẫu Playwright Python reconnaissance-then-action |
| `github/awesome-copilot` | MIT | Đã tải chọn lọc 5 `SKILL.md` + `LICENSE` | Mẫu documentation (Diátaxis), ADR, specification, pytest-coverage, security-review |
| `microsoft/playwright-cli` | Apache-2.0 | Chỉ tham khảo | Runtime scraper dùng `playwright-python` nên không cần vendor |
| `googleworkspace/cli` | Apache-2.0 | Chỉ tham khảo | Runtime đồng bộ Python dùng `gspread` + `google-auth` |
| `openai/skills` | Không khai báo license gốc | Không tải về | Chỉ khảo sát đối chiếu cấu trúc |
