---
name: project-discovery
description: Surveys repository layout, git state, existing code/configs, environment versions, and prior agent rules before making changes. Use at phase P00, when onboarding to a task, or whenever workspace structure or installed tooling is uncertain.
metadata:
  version: "2.0"
  phase: "P00"
  owner: "R01"
  source_basis: "custom-repo-skill"
---

# Project Discovery

## 1. Metadata & Description
- **Skill ID**: `project-discovery`
- **Primary Roles**: `R01` (Orchestrator)
- **Description**: Khảo sát hiện trạng repository, nhánh/trạng thái Git, tài liệu, cấu hình, công cụ runtime và các quy tắc/skills hiện hữu trước khi thay đổi, tránh trùng lặp, ghi đè hay giả định sai.

## 2. Activation Conditions
- **Kích hoạt khi**: bắt đầu P00 (Repository Discovery), nhận task chạm nhiều module/thư mục, nghi ngờ sai khác môi trường (Python PATH, `.venv`, Playwright browser), hoặc tiếp nhận repo chưa đọc trong phiên hiện tại.
- **Không kích hoạt khi**: sửa nhỏ cục bộ trong file đã đọc ngay trong cùng phiên và không đổi dependency hay cấu trúc.

## 3. Responsibilities
- Lập kiểm kê cấu trúc, công nghệ, quyết định kiến trúc, khoảng trống governance, và rủi ro hiện hữu.
- Xác định tài sản tái sử dụng được và đánh giá tác động trước khi di chuyển/sửa file.

## 4. Inputs
- Repository root, `AGENTS.md`, `.gitignore`, `README.md`, `pyproject.toml`, trạng thái Git.

## 5. Execution Steps
1. Liệt kê cấu trúc repository (gồm file ẩn quan trọng; bỏ qua `.git/objects/`, `.venv/`).
2. Đọc `README.md`, `AGENTS.md`, cấu hình package, `.gitignore`, và kiểm tra `.agents/`, `CLAUDE.md`, `.cursorrules`.
3. Kiểm tra `git branch -a`, `git status -s`, `git log -n 5 --oneline` để bảo vệ thay đổi chưa commit.
4. Xác minh phiên bản Python, công cụ trên PATH (phát hiện bẫy bản Python cũ như `pytest.exe` Python 3.8), `.venv`, và các package đã cài.
5. Phát hiện trùng lặp, mâu thuẫn tài liệu, khoảng trống `.gitignore`/governance và liệt kê thành phần tái sử dụng.
6. Viết/cập nhật `docs/00-project-foundation/REPOSITORY_DISCOVERY.md` kèm đánh giá tác động đề xuất.

## 6. Outputs
- `docs/00-project-foundation/REPOSITORY_DISCOVERY.md`
- Danh sách rủi ro, tài sản tái sử dụng và đề xuất chỉnh sửa an toàn.

## 7. Constraints
- Không xóa/sửa mã nguồn hay ghi đè thay đổi chưa commit trong bước khảo sát.
- Mọi nhận định về phiên bản/trạng thái phải có bằng chứng từ lệnh hoặc file đã đọc.

## 8. Quality Checklist
- [ ] Đã kiểm tra Git branch, status và file hiện hữu.
- [ ] Đã kiểm tra xung đột PATH/Python version (đặc biệt trên Windows).
- [ ] Đã kiểm tra `.gitignore` cho secrets, DB, logs, và runtime data.
- [ ] Đã liệt kê rõ thành phần tái sử dụng và rủi ro.

## 9. Reference Materials
- [docs/00-project-foundation/REPOSITORY_DISCOVERY.md](../../../docs/00-project-foundation/REPOSITORY_DISCOVERY.md)
- [.agents/policies/repository-standards.md](../../policies/repository-standards.md)
- [.agents/references/official-sources.md](../../references/official-sources.md)
