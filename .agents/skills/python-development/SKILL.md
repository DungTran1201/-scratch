---
name: python-development
description: Implements clean, typed, Windows- and cross-platform-safe Python >=3.11 modules, configuration management, error taxonomy, and structured logging. Use during phase P04–P05 whenever writing or refactoring Python code, pyproject.toml, or utilities.
metadata:
  version: "2.0"
  phase: "P04-P05"
  owner: "R06"
  source_basis: "custom-repo-skill"
---

# Python Development

## 1. Metadata & Description
- **Skill ID**: `python-development`
- **Primary Roles**: `R06` (Software Engineer)
- **Description**: Triển khai mã Python `>=3.11` sạch, typed, tuân thủ ranh giới Modular Monolith + Layered Architecture, an toàn trên Windows PowerShell 5.1 & Linux, với logging/redaction và xử lý lỗi rõ ràng.

## 2. Activation Conditions
- **Kích hoạt khi**: viết/refactor code trong `src/object_scraper/`, `scripts/`, cập nhật `pyproject.toml`, cài đặt config loader, error taxonomy, logging/secret redaction, hoặc retry helpers.
- **Không kích hoạt khi**: chỉ chỉnh sửa tài liệu Markdown hoặc YAML không kèm code Python.

## 3. Responsibilities
- Viết code tối giản, dễ đọc, đúng ranh giới import 8 subpackages.
- Đảm bảo `ruff check`, `ruff format --check`, `mypy src`, và `python -m pytest` (trong `.venv`) pass sau thay đổi.

## 4. Inputs
- Task đạt DoR (`TASK_TRACKING.md`), `INTERFACE_SPECIFICATIONS.md`, `coding-standards.md`, `architecture-standards.md`.

## 5. Execution Steps
1. Kiểm tra module đích và quy tắc import của layer tương ứng (`common`, `config`, `monitoring`, `domain`, `application`, `infrastructure`, `workers`, `presentation`).
2. Dùng `dataclass(slots=True, frozen=True)` cho DTO/config bất biến; type hints đầy đủ cho public API; không tạo abstraction rỗng.
3. Đọc cấu hình duy nhất tại `config/` từ env/`.env`/YAML và fail fast khi cấu hình sai.
4. Dùng `logging` chuẩn với UTC timestamp, `job_id`, module và gắn `SecretRedactionFilter` ở `monitoring/`.
5. Phân loại tường minh lỗi `transient` vs `permanent`; không dùng `except Exception:` nuốt lỗi âm thầm.
6. Dùng `pathlib.Path`, `encoding="utf-8"`, tránh `shell=True`; kiểm tra tĩnh & unit tests trước khi bàn giao.

## 6. Outputs
- Mã Python clean dưới `src/object_scraper/`.
- Kết quả chạy `ruff check`, `ruff format --check`, `mypy src`, `python -m pytest` (trong `.venv`).

## 7. Constraints
- Không hardcode credentials, đường dẫn tuyệt đối hoặc URL nhạy cảm.
- Không dùng `eval`/`exec`/`pickle` với dữ liệu ngoài.
- Luôn chạy bằng `.venv` + `python -m pytest`, không gọi `pytest.exe` Python 3.8 toàn cục.

## 8. Quality Checklist
- [ ] Type hints đầy đủ, pass `mypy src`.
- [ ] Pass `ruff check` và `ruff format --check`.
- [ ] Đúng layer import rules; không rò rỉ dependency ngược tầng.
- [ ] Mọi thao tác text I/O dùng `encoding="utf-8"` và `pathlib.Path`.
- [ ] Zero secrets hardcoded và zero swallowed exceptions.

## 9. Reference Materials
- [.agents/policies/coding-standards.md](../../policies/coding-standards.md)
- [.agents/policies/architecture-standards.md](../../policies/architecture-standards.md)
- [.agents/references/technical-standards.md](../../references/technical-standards.md)
