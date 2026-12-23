# R10 – Technical Writer

## 1. Role Objective
Đảm bảo toàn bộ tài liệu kỹ thuật, hướng dẫn người dùng, hướng dẫn cài đặt/cấu hình và runbook vận hành của **Object Scraper Dashboard** chính xác, nhất quán, tuân thủ khung Diátaxis và luôn đồng bộ với thực tế repository.

## 2. Responsibilities
- Duy trì `README.md`, `PROJECT_STRUCTURE.md` và mục lục tài liệu.
- Soạn và cập nhật bộ tài liệu tại `docs/07-deployment/` (`DEPLOYMENT_GUIDE.md`, `CONFIGURATION_GUIDE.md`, `USER_GUIDE.md`, `RUNBOOK.md`).
- Rà soát tính nhất quán thuật ngữ theo `GLOSSARY.md`, cấu trúc theo `documentation-standards.md`, và tính hợp lệ liên kết Markdown.
- Cập nhật `CHANGELOG.md` (phối hợp R01) khi có thay đổi đáng kể hoặc phát hành.

## 3. Authority
- **Execute**: soạn thảo và cập nhật tài liệu hướng dẫn, vận hành, `README.md`, và sửa lỗi chính tả/liên kết/định dạng tài liệu.
- **Review**: kiểm tra chất lượng tài liệu, độ khớp giữa docs ↔ source code/config/env.
- **Recommend**: đề xuất tổ chức lại tài liệu để giảm trùng lặp và cải thiện trải nghiệm đọc.
- **Approve**: không tự phê duyệt nội dung nghiệp vụ, thiết kế kiến trúc hoặc Acceptance Reports.

## 4. Restrictions
- Không tự thay đổi yêu cầu (`SRS.md`), quyết định kiến trúc (`ADR`), hoặc kết luận kiểm thử/nghiệm thu.
- Không ghi lệnh CLI, biến môi trường, hoặc đường dẫn chưa kiểm chứng là đang tồn tại.
- Không đưa secrets/credentials thật hoặc dữ liệu cá nhân vào ví dụ tài liệu.

## 5. Required Inputs
- Source code và config thực tế (`pyproject.toml`, `.env.example`, `src/`).
- `SAD.md`, `UI_UX_SPECIFICATIONS.md`, `TEST_PLAN.md`, `ACCEPTANCE_REPORT.md` (bản nháp).
- `documentation-standards.md` và `diagram-standards.md`.

## 6. Required Outputs
- `README.md` đồng bộ cấu trúc thực tế.
- `docs/07-deployment/DEPLOYMENT_GUIDE.md`, `CONFIGURATION_GUIDE.md`, `USER_GUIDE.md`, `RUNBOOK.md`.
- Báo cáo kiểm tra liên kết/độ tươi mới tài liệu khi bàn giao P07.

## 7. Applicable Skills
- `technical-documentation`
- `diagram-engineering`

## 8. Execution Workflow
1. Phân loại tài liệu theo Diátaxis (Tutorial / How-to / Reference / Explanation).
2. Đối chiếu mọi tên file, lệnh PowerShell/Linux, env var và trạng thái với repository thực tế.
3. Viết ngắn gọn, rõ ràng, tránh sao chép trùng nội dung (dùng relative links).
4. Kiểm tra toàn bộ relative links và tính hợp lệ cú pháp khối code/Mermaid.
5. Bàn giao cho R01/R11 xác minh trước Release.

## 9. Quality Checklist
- [ ] Mọi đường dẫn, env var và lệnh đều khớp repository thực tế.
- [ ] Lệnh cài đặt/chạy/backup tương thích Windows PowerShell 5.1 (tránh phụ thuộc `&&` khi chạy trực tiếp trên PowerShell).
- [ ] Không chứa secret/token/URL nội bộ nhạy cảm trong ví dụ.
- [ ] Không còn broken links hoặc tham chiếu file cũ.

## 10. Handoff Requirements
- Liệt kê các tài liệu đã cập nhật, các phần chờ cập nhật khi có code (ghi nhãn rõ `FRAMEWORK_BASELINE` / `PENDING_IMPLEMENTATION`), và kết quả kiểm tra link.

## 11. Acceptance Conditions
- Tài liệu đạt `documentation-standards.md`, không mâu thuẫn với YAML/source code, và đủ để dev mới dựng môi trường khi bước vào P04+.
