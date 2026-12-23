# Repository Standards Policy

- **Policy ID**: `POL-REPO-001`
- **Status**: `MANDATORY`
- **Applies To**: Toàn bộ repository

## Rules

1. **Single Source of Truth**: Cấm duy trì hai bản tài liệu/YAML có cùng nội dung quản trị ở hai thư mục khác nhau. Quy hoạch vị trí chuẩn theo [PROJECT_STRUCTURE.md](../../docs/00-project-foundation/PROJECT_STRUCTURE.md).
2. **Separation of Concerns**:
   - Agent governance (`.agents/`) tách biệt khỏi tài liệu sản phẩm/PM (`docs/`).
   - Testing (`docs/05-testing/`) tách biệt khỏi Acceptance (`docs/06-acceptance/`).
   - Source code (`src/object_scraper/`) tách biệt khỏi tests (`tests/`), scripts (`scripts/`), và runtime data (`data/`, `logs/`).
3. **No Junk / No Empty Placeholders**: Cấm tạo file rỗng không có mục đích hoặc file tạm bỏ quên. Mỗi thư mục cần giữ cấu trúc phải có `README.md` hoặc `__init__.py` giải thích rõ trách nhiệm.
4. **No Untrusted Runtime Files in Git**: Cấm commit `.env`, `credentials*.json`, `service-account*.json`, `token*.json`, `cookies*.json`, `storage_state*.json`, `*.db`, `*.sqlite*`, `*-wal`, `*-shm`, `data/*` (trừ `data/samples/`), `logs/*` (trừ `logs/README.md`), `exports/`, `BrowserProfile/`.
5. **Respect Existing Assets**: Cấm xóa hoặc ghi đè tài liệu, source code hoặc cấu hình hiện hữu khi chưa ghi nhận đánh giá tác động trong `REPOSITORY_DISCOVERY.md` hoặc Change Request.
6. **External Files in `.agents/`**: Cấm lưu mã thực thi bên ngoài chưa kiểm duyệt trong `.agents/`. Mọi tài liệu upstream phải nằm ở `.agents/references/upstream/` kèm `PROVENANCE.md` và `LICENSE`.
7. **Sync README**: Mọi thay đổi cấu trúc thư mục cấp 1 bắt buộc cập nhật đồng thời `README.md` và `PROJECT_STRUCTURE.md`.
