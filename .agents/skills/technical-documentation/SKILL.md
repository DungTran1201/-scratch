---
name: technical-documentation
description: Authors, maintains, and audits concise technical documentation using the Diataxis framework (README, Deployment Guide, Configuration Guide, User Guide, Runbook, Release Notes). Use at phase P07 or whenever syncing docs with repository changes.
metadata:
  version: "2.0"
  phase: "P07"
  owner: "R10"
  source_basis: "adapted-from-awesome-copilot-documentation-writer"
---

# Technical Documentation (Diátaxis)

## 1. Metadata & Description
- **Skill ID**: `technical-documentation`
- **Primary Roles**: `R10` (Technical Writer)
- **Description**: Xây dựng và kiểm định tài liệu kỹ thuật/vận hành rõ ràng, chính xác, theo khung **Diátaxis** (Tutorial, How-to, Reference, Explanation) và đồng bộ 100% với cấu trúc/mã nguồn thực tế của **Object Scraper Dashboard**.

## 2. Activation Conditions
- **Kích hoạt khi**: thực hiện P07 (Acceptance & Release), cập nhật `README.md`, soạn/sửa `docs/07-deployment/` (`DEPLOYMENT_GUIDE.md`, `CONFIGURATION_GUIDE.md`, `USER_GUIDE.md`, `RUNBOOK.md`), hoặc đồng bộ tài liệu sau thay đổi cấu trúc/config/schema/CLI.
- **Không kích hoạt khi**: sửa nội bộ hàm không đổi API, hành vi, cấu hình hay hướng dẫn sử dụng.

## 3. Responsibilities
- Giữ tài liệu chính xác với hiện trạng repository (ghi rõ nhãn `BASELINE`/`PENDING_IMPLEMENTATION` cho phần chưa có code).
- Đảm bảo lệnh cài đặt/kiểm thử tương thích Windows PowerShell 5.1 và `.venv` (`python -m pytest`).
- Kiểm tra toàn bộ relative links và tính nhất quán thuật ngữ theo `GLOSSARY.md`.

## 4. Inputs
- Mã nguồn/cấu trúc thư mục thực tế, `pyproject.toml`, `requirements.txt`, `.env.example`.
- `SAD.md`, `UI_UX_SPECIFICATIONS.md`, `TEST_REPORT`, `ACCEPTANCE_REPORT`.
- `.agents/policies/documentation-standards.md`, `.agents/workflows/documentation-lifecycle.yaml`.

## 5. Execution Steps
1. Chọn đúng góc Diátaxis cho từng tài liệu: Tutorial (người mới), How-to (tác vụ cụ thể), Reference (bảng env/lệnh/schema), Explanation (lý do kiến trúc).
2. Kiểm chứng từng đường dẫn file, biến môi trường, cờ cấu hình và lệnh CLI ngay trên repository trước khi ghi.
3. Với Windows PowerShell 5.1, viết lệnh không phụ thuộc `&&`/`rm -rf` và nhấn mạnh `.venv` + `python -m pytest`.
4. Dùng relative Markdown links thay vì sao chép lặp lại thông tin giữa nhiều file.
5. Kiểm tra không có secrets thật hoặc URL nội bộ nhạy cảm trong ví dụ.
6. Chạy kiểm tra link và đối chiếu `artifact-matrix.yaml` trước khi bàn giao R01/R11.

## 6. Outputs
- `README.md` đồng bộ.
- `docs/07-deployment/DEPLOYMENT_GUIDE.md`, `CONFIGURATION_GUIDE.md`, `USER_GUIDE.md`, `RUNBOOK.md`.
- Cập nhật `CHANGELOG.md` (phối hợp R01).

## 7. Constraints
- Không tuyên bố tính năng chưa triển khai là đang hoạt động.
- Không sao chép toàn văn nội dung Skills/Policies vào `README.md` hoặc `AGENTS.md`.
- Không đưa secrets/credentials thật vào ví dụ.

## 8. Quality Checklist
- [ ] Metadata tài liệu đầy đủ (ID, Status, Date, Owner).
- [ ] Mọi đường dẫn tương đối đều tồn tại.
- [ ] Lệnh ví dụ đúng cú pháp Windows PowerShell 5.1 và `.venv`.
- [ ] Thuật ngữ khớp `GLOSSARY.md`.
- [ ] Trạng thái `FRAMEWORK_BASELINE` / `PENDING_IMPLEMENTATION` được ghi trung thực nếu chưa có code.

## 9. Reference Materials
- [.agents/policies/documentation-standards.md](../../policies/documentation-standards.md)
- [.agents/workflows/documentation-lifecycle.yaml](../../workflows/documentation-lifecycle.yaml)
- [.agents/references/upstream/awesome-copilot/documentation-writer.SKILL.md](../../references/upstream/awesome-copilot/documentation-writer.SKILL.md)
- [Diátaxis Framework](https://diataxis.fr/)
