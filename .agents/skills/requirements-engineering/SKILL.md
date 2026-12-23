---
name: requirements-engineering
description: Defines functional/non-functional requirements, user stories, use cases, business rules, data contracts, and testable acceptance criteria. Use at phase P01 or when scoping features or analyzing change requests.
metadata:
  version: "2.0"
  phase: "P01"
  owner: "R03"
  source_basis: "adapted-from-awesome-copilot-create-specification"
---

# Requirements Engineering

## 1. Metadata & Description
- **Skill ID**: `requirements-engineering`
- **Primary Roles**: `R03` (Business Analyst), hỗ trợ `R02` (Product Owner) và `R11` (Acceptance Reviewer)
- **Description**: Chuẩn hóa yêu cầu nghiệp vụ của **Object Scraper Dashboard** thành SRS (`FR-*`, `NFR-*`), User Stories (`US-*`), Use Cases (`UC-*`), Business Rules (`BR-*`), và Acceptance Criteria (`AC-*`) kiểm thử được kèm truy vết.

## 2. Activation Conditions
- **Kích hoạt khi**: thực hiện P01 (Requirements Engineering), thêm/sửa tính năng sản phẩm, phân tích Change Request, hoặc làm rõ mâu thuẫn yêu cầu/AC.
- **Không kích hoạt khi**: sửa defect nhỏ có hành vi mong đợi đã được khóa rõ trong SRS và test hiện hành.

## 3. Responsibilities
- Giữ rõ ranh giới In-Scope vs Out-of-Scope theo `PROJECT_SCOPE.md`.
- Viết yêu cầu rõ ràng, không mơ hồ, bao phủ luồng lỗi/ngoại lệ và khả năng kiểm thử.
- Cập nhật phần Requirements của `REQUIREMENT_TRACEABILITY_MATRIX.md`.

## 4. Inputs
- `docs/00-project-foundation/PROJECT_BRIEF.md`, `PROJECT_SCOPE.md`, `GLOSSARY.md`, `CONSTRAINTS.md`.
- Yêu cầu hoặc Change Request từ người dùng (`R02`).

## 5. Execution Steps
1. Kiểm tra yêu cầu khớp `PROJECT_SCOPE.md`; đẩy các ý tưởng ngoài phạm vi (Vector DB, RAG, Multi-Agent, AI Vision, Microservices) sang đề xuất Change Request riêng.
2. Phân tích quy trình nghiệp vụ (`BUSINESS_PROCESS_ANALYSIS.md`) và luồng dữ liệu (`DATA_FLOW_ANALYSIS.md`), chốt `BR-*`.
3. Định mã duy nhất: `FR-NNN`, `NFR-NNN`, `US-NNN`, `UC-NNN`, `AC-NNN`.
4. Đặc tả Data Contract tối thiểu cho 9 nhóm thuộc tính (`Product Name`, `Description`, `Category`, `Material`, `Dimensions`, `Weight`, `Color`, `Product Features`, `Source URL`) cùng ảnh và `raw_attributes_json`.
5. Mô tả đầy đủ edge cases: URL trùng/sai, HTTP 403/404/429/5xx, timeout, JS lazy-load, thiếu ảnh/thuộc tính, hủy job, restart app, Google Sheets quota/credential lỗi.
6. Cập nhật RTM và trình `R02` (người dùng) phê duyệt nghiệp vụ.

## 6. Outputs
- `docs/01-requirements/SRS.md`, `USER_STORIES.md`, `USE_CASES.md`.
- `docs/02-analysis/BUSINESS_PROCESS_ANALYSIS.md`, `DATA_FLOW_ANALYSIS.md`, `BUSINESS_RULES.md`.
- Cập nhật liên kết Requirements trong `docs/06-acceptance/REQUIREMENT_TRACEABILITY_MATRIX.md`.

## 7. Constraints
- Không tự phê duyệt phạm vi/SRS cuối cùng thay `R02` (người dùng).
- Không áp đặt chi tiết thiết kế hạ tầng (thuộc `R04`) trong yêu cầu nghiệp vụ.
- Không viết `AC-*` không thể kiểm chứng bằng bằng chứng cụ thể.

## 8. Quality Checklist
- [ ] Mọi `FR-*`/`NFR-*`/`UC-*`/`AC-*` có ID duy nhất và đúng thuật ngữ `GLOSSARY.md`.
- [ ] Mỗi `FR-*` có ít nhất một `AC-*` đo lường được và mô tả lỗi/edge case.
- [ ] Đã bao phủ `robots.txt`, rate limit, partial success và retry.
- [ ] RTM đã được điền liên kết Requirement → AC.

## 9. Reference Materials
- [.agents/templates/srs-template.md](../../templates/srs-template.md)
- [.agents/templates/use-case-template.md](../../templates/use-case-template.md)
- [.agents/templates/user-story-template.md](../../templates/user-story-template.md)
- [.agents/governance/traceability-rules.yaml](../../governance/traceability-rules.yaml)
- [.agents/references/upstream/awesome-copilot/create-specification.SKILL.md](../../references/upstream/awesome-copilot/create-specification.SKILL.md)
