# Agent Skills Research & Evaluation Report

- **Phase**: P01 – Research & Download Agent Skills
- **Date**: 2026-12-23
- **Project**: Object Scraper Dashboard
- **Verification Tools**: Web search (`search_web`), GitHub REST API via `gh api`, PyPI JSON API

## 1. Tóm tắt chiến lược

1. **Ưu tiên nguồn chính thức**: sử dụng specification gốc (`agentskills/agentskills`, `agentsmd/agents.md`), skill chính thức đi kèm framework (`streamlit/streamlit`), và tài liệu chính thức của thư viện runtime (`playwright-python`, `beautifulsoup4`, `pandas`, `openpyxl`, `gspread`, `google-auth`, `sqlite3`).
2. **Tải về chọn lọc, an toàn**: chỉ tải 18 file tài liệu `.md` và `LICENSE` (~199.8 KB) đã xác minh license `Apache-2.0`/`MIT`, ghim theo commit SHA, lưu tách riêng trong `.agents/references/upstream/` kèm `PROVENANCE.md`. Không tải mã thực thi không cần thiết, không copy toàn bộ repository lớn.
3. **Không dùng nguyên bản mù quáng**: mọi `SKILL.md` trong `.agents/skills/` được xây dựng/tùy chỉnh riêng cho **Object Scraper Dashboard**, tuân thủ đầy đủ chuẩn `agentskills.io` (YAML frontmatter `name`, `description`, `metadata`, progressive disclosure) và các ràng buộc kiến trúc của dự án.

## 2. Bảng đánh giá các nguồn đã nghiên cứu

| Chủ đề | Nguồn / Repository | URL | License | Commit / Version | Mức độ phù hợp | Quyết định |
| --- | --- | --- | --- | --- | --- | --- |
| Agent Skills Spec | `agentskills/agentskills` | https://github.com/agentskills/agentskills | Apache-2.0 | `83021e2be457a9b6679148719c1f6074f0ad975e` | Rất cao (chuẩn format `SKILL.md`) | Tham khảo trực tiếp, áp dụng vào mọi skill |
| AGENTS.md Spec | `agentsmd/agents.md` | https://github.com/agentsmd/agents.md | MIT | `d001185d792eb6402a58e4cbef1c228b309ec25d` | Rất cao (chuẩn file điều phối gốc) | Tham khảo trực tiếp, áp dụng cho `AGENTS.md` |
| Streamlit (Official Skill) | `streamlit/streamlit` (`developing-with-streamlit` v1.69) | https://github.com/streamlit/streamlit | Apache-2.0 | `785ca24c557fd86aa2b6bbe34e6811eeba39f19b` | Rất cao (khớp PyPI `1.69.0`, có `dashboards.md`, `session-state.md`, `performance.md`, `testing.md`, `media-display.md`, `data-display.md`) | **Đã tải chọn lọc** (`SKILL.md` + 8 refs + `LICENSE`) |
| Streamlit Bootstrap | `streamlit/agent-skills` | https://github.com/streamlit/agent-skills | Apache-2.0 | `c69a265613f17cdd69d42e6f67b704214178fae5` | Trung bình (chỉ là bootstrap trỏ sang skill đã bundle trong `streamlit`) | Chỉ tham khảo (không trùng lặp) |
| Playwright CLI + Skills | `microsoft/playwright-cli` | https://github.com/microsoft/playwright-cli | Apache-2.0 | `e21cc1fbaaff0f57dedc4e1a07f174978f729403` | Trung bình (hữu ích nếu agent cần điều khiển browser CLI daemon; runtime scraper dùng `playwright-python`) | Chỉ tham khảo |
| Playwright Python Testing Pattern | `anthropics/skills` (`skills/webapp-testing`) | https://github.com/anthropics/skills | Apache-2.0 (tại `skills/webapp-testing/LICENSE.txt`; repo root không khai báo license chung) | `719bc4d770751e89b8937629f83a2f87bcdef070` | Cao cho mẫu `sync_playwright` reconnaissance-then-action | **Đã tải** `SKILL.md` + `LICENSE.txt` (bỏ `scripts/` và `examples/`) |
| Docs / ADR / Spec / Pytest / Security | `github/awesome-copilot` | https://github.com/github/awesome-copilot | MIT | `72b50b3a8e3730d0d4f715cb8202740894414f74` | Cao về khung Diátaxis, ADR, specification, `pytest --cov`, security-review | **Đã tải chọn lọc** 5 `SKILL.md` + `LICENSE` |
| Codex Skills Catalog | `openai/skills` | https://github.com/openai/skills | Không khai báo license tại root | `2026-10-28` | Thấp–trung bình (không có skill SQLite/BS4/gspread; thiếu license chung) | **Không tải** |
| Playwright Python Docs | Official Docs | https://playwright.dev/python/docs/intro | Apache-2.0 | PyPI `1.66.1` (`>=3.10`) | Rất cao | Tham khảo + xây custom skill `web-scraping` |
| BeautifulSoup4 Docs | Official Docs | https://www.crummy.com/software/BeautifulSoup/bs4/doc/ | MIT | PyPI `4.15.0` (`>=3.7.0`) | Rất cao (không có official Agent Skill) | Tham khảo + xây custom skill `web-scraping` |
| Python `sqlite3` Docs | Official Docs | https://docs.python.org/3/library/sqlite3.html | PSF | stdlib (`3.14.10` host) | Rất cao (không có official Agent Skill) | Tham khảo + xây custom skill `database-management` |
| pandas Docs | Official Docs | https://pandas.pydata.org/docs/ | BSD-3-Clause | PyPI `3.1.2` (`>=3.11`) | Rất cao | Tham khảo + xây custom skill `data-export` |
| openpyxl Docs | Official Docs | https://openpyxl.readthedocs.io/ | MIT | PyPI `3.1.5` (`>=3.8`) | Rất cao | Tham khảo + xây custom skill `data-export` |
| `gspread` & Google Sheets API v4 | `burnash/gspread` / Google Docs | https://docs.gspread.org/ & https://developers.google.com/sheets/api/quickstart/python | MIT (`LICENSE.txt` xác minh) / Apache-2.0 | PyPI `gspread 6.2.1`, `google-auth 2.63.7` | Rất cao (không có official Agent Skill) | Tham khảo + xây custom skill `google-sheets-integration` |
| `googleworkspace/cli` | `googleworkspace/cli` | https://github.com/googleworkspace/cli | Apache-2.0 | `pushed_at: 2026-12-15` | Thấp cho runtime Python app (hợp CLI automation bên ngoài) | Chỉ tham khảo |
| Python QA Tooling | `pytest-dev/pytest`, `astral-sh/ruff`, `mypy` | https://docs.pytest.org/ / https://docs.astral.sh/ruff/ / https://mypy.readthedocs.io/ | MIT | PyPI `pytest 9.2.0`, `ruff 0.17.8`, `mypy 2.5.0` | Rất cao | Tham khảo + tích hợp vào `python-development` & `testing-quality` |

## 3. Phát hiện kỹ thuật quan trọng từ khảo sát

1. **Streamlit 1.69+**:
   - `use_container_width` đã deprecated → dùng `width="stretch"` hoặc `width="content"`.
   - `st.components.v1.html` / `iframe` đã deprecated → ưu tiên native `st.*`; dùng `st.html` / `st.iframe` khi cần.
   - Tài liệu chính thức nhấn mạnh `alt=` trên media/chart/table, label rõ cho widget, `st.error` cho lỗi nghiêm trọng, `AppTest` cho test tự động.
2. **Ràng buộc Python**:
   - `streamlit 1.69.0` và `pandas 3.1.2` đều yêu cầu `requires-python >= 3.11`.
   - `pandas` đã lên major `3.x` — cần tuân thủ tránh chained assignment và xử lý kiểu chuỗi/`NaN` rõ ràng.
3. **Không tồn tại official Agent Skill cho toàn bộ stack scraping**:
   - Các thư viện `beautifulsoup4`, `sqlite3`, `gspread`, `openpyxl`, `pandas` không có repository Agent Skill chính thức → bắt buộc tự biên soạn skill riêng dựa trên official docs.
4. **Rủi ro an toàn của upstream skills cộng đồng**:
   - Một số skill trong `awesome-copilot` chứa placeholder `${input:...}` hoặc hướng dẫn giả định MCP Server/100% line coverage cứng nhắc. Đã đánh giá và điều chỉnh thành quy tắc thực tế (ví dụ coverage có ngưỡng rủi ro hợp lý cho nhánh logic nghiệp vụ thay vì chạy đua 100% cơ học với UI glue code).
   - Không tải `scripts/with_server.py` từ `anthropics/skills` để tránh mang vào script chưa audit cho Windows PowerShell.

## 4. Mapping nguồn → Skills nội bộ

| Skill trong `.agents/skills/` | Nguồn gốc xây dựng |
| --- | --- |
| `project-discovery` | Tự xây dựng (dựa trên quy trình P00 và `agentsmd/agents.md`) |
| `requirements-engineering` | Tùy chỉnh từ `awesome-copilot/create-specification.SKILL.md` + ngữ cảnh Object Scraper Dashboard |
| `software-architecture` | Tùy chỉnh từ `awesome-copilot/create-adr.SKILL.md` + chuẩn kiến trúc phân lớp dự án |
| `python-development` | Tự xây dựng (dựa trên Python >=3.11, Ruff, mypy, Windows/UTF-8 conventions) |
| `web-scraping` | Tùy chỉnh từ `anthropics/skills/webapp-testing` + official Playwright Python & BeautifulSoup4 docs |
| `streamlit-dashboard` | Tùy chỉnh và rút gọn định tuyến từ `streamlit/streamlit` v1.69 `developing-with-streamlit` |
| `database-management` | Tự xây dựng (dựa trên Python `sqlite3` official docs, WAL/FK/migrations/concurrency) |
| `data-export` | Tự xây dựng (dựa trên pandas 3.x, openpyxl 3.1.5, OWASP CSV Injection) |
| `google-sheets-integration` | Tự xây dựng (dựa trên gspread 6.2.1, google-auth, Google Sheets API v4) |
| `testing-quality` | Tùy chỉnh từ `awesome-copilot/pytest-coverage.SKILL.md` + `streamlit/testing.md` + pytest 9.x |
| `security-compliance` | Tùy chỉnh từ `awesome-copilot/security-review.SKILL.md` + OWASP CSV Injection + SSRF/RFC 9309 |
| `documentation` | Tùy chỉnh từ `awesome-copilot/documentation-writer.SKILL.md` (Diátaxis) |

## 5. Xác minh file tải về

- Toàn bộ 18 file trong `.agents/references/upstream/` đã được xác minh tồn tại, khác rỗng, chỉ chứa phần mở rộng `.md`, `.txt`, hoặc file `LICENSE`.
- Tổng dung lượng: `199,810` bytes (~195 KB).
- Không có file bị lỗi tải do thiếu Internet hoặc bị chặn quyền.
- Ghi nhận đầy đủ tại `.agents/references/upstream/PROVENANCE.md`.
