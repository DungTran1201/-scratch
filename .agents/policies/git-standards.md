# Git Standards Policy

- **Policy ID**: `POL-GIT-001`
- **Status**: `MANDATORY`
- **Applies To**: Mọi thao tác Git trong repository

## Rules

1. **No Unrequested Commit / Push**: AI Coding Agent **cấm** tự ý chạy `git commit` hoặc `git push` nếu người dùng chưa yêu cầu tường minh.
2. **No Destructive Commands**: Cấm `git reset --hard`, `git checkout --`, `git clean -fd`, `git push --force` trên thay đổi chưa commit của người dùng trừ khi có chỉ thị rõ ràng.
3. **Branch Naming**: Giữ `main` luôn ổn định; tạo nhánh ngắn hạn theo loại việc: `feat/<scope>`, `fix/<scope>`, `docs/<scope>`, `test/<scope>`, `refactor/<scope>`, `chore/<scope>`.
4. **Commit Convention**: Sử dụng Conventional Commits ngắn gọn (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `security:`), tham chiếu Task ID / Requirement ID khi phù hợp.
5. **Pre-Handoff Audit**: Trước khi bàn giao, bắt buộc chạy `git status -s` (và `git diff` nếu sửa file tracked) để bảo đảm không lọt secret, file DB, log hoặc file rác.
6. **Review Gate**: Không gộp code khi `ruff`, `mypy`, hoặc `python -m pytest` liên quan còn fail (với task có code).
