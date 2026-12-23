---
name: database-management
description: Designs and maintains SQLite persistence, WAL concurrency pragmas, foreign-key schema migrations, parameterized repositories, startup recovery, and backup procedures. Use for database design, migrations, and storage adapters.
metadata:
  version: "2.0"
  phase: "P02-P05"
  owner: "R07"
  source_basis: "custom-repo-skill"
---

# Database Management (SQLite)

## 1. Metadata & Description
- **Skill ID**: `database-management`
- **Primary Roles**: `R07` (Data Engineer), `R06` (Software Engineer khi triển khai adapter)
- **Description**: Quản lý SQLite làm single source of truth cho **Object Scraper Dashboard**: thiết kế schema/ERD/Data Dictionary, WAL concurrency, parameterized repositories, migrations idempotent, startup recovery và backup an toàn.

## 2. Activation Conditions
- **Kích hoạt khi**: thiết kế `DATABASE_DESIGN.md` / `DATA_DICTIONARY.md` / ERD, viết SQL migrations, tạo/sửa persistence adapter trong `infrastructure/`, tối ưu index, hay debug lỗi `database is locked`.
- **Không kích hoạt khi**: sửa layout UI hoặc export formatting thuần không chạm schema/query.

## 3. Responsibilities
- Cô lập 100% SQL trong adapter persistence thuộc `infrastructure/`.
- Đảm bảo an toàn đa luồng giữa worker thread ghi tiến trình và Dashboard đọc.
- Ngăn SQL injection và mất dữ liệu khi ứng dụng restart.

## 4. Inputs
- `docs/01-requirements/SRS.md`, `docs/02-analysis/DATA_FLOW_ANALYSIS.md`, `SAD.md`.

## 5. Execution Steps
1. Thiết kế các bảng cốt lõi: `products`, `product_images`, `scrape_jobs`, `scrape_job_items`, `scrape_logs`, `sync_checkpoints`, `schema_migrations` kèm FK, UNIQUE constraints và index lọc/sort chính.
2. Cấu hình mọi connection: `row_factory = sqlite3.Row`, `PRAGMA foreign_keys = ON;`, `PRAGMA busy_timeout = 5000;`, và `PRAGMA journal_mode = WAL;` (trên DB file thực).
3. Mở connection per-operation/per-thread qua context manager; không chia sẻ một `sqlite3.Connection` mutable xuyên nhiều thread.
4. Dùng 100% parameterized queries (`?`) và allowlist cột động (`ORDER BY`/filter); upsert idempotent theo `product_key`.
5. Không giữ transaction SQLite mở trong lúc chờ Playwright/HTTP/Google Sheets API.
6. Triển khai migration runner đánh số idempotent, startup recovery (chuyển job kẹt `running` → `interrupted`), và backup qua `sqlite3.Connection.backup()`.

## 6. Outputs
- `docs/03-architecture/DATABASE_DESIGN.md`, `DATA_DICTIONARY.md`, ERD tại `docs/diagrams/database/`.
- SQL migrations và repository adapters trong `src/object_scraper/infrastructure/`.

## 7. Constraints
- Zero SQL ngoài tầng `infrastructure/`.
- Zero string concatenation/f-string cho giá trị người dùng/scraped trong SQL.
- Không commit `*.db`, `*.sqlite*`, `*-wal`, `*-shm`.

## 8. Quality Checklist
- [ ] Đủ 9 thuộc tính sản phẩm + `raw_attributes_json` + `product_key` + `content_hash`.
- [ ] `foreign_keys = ON`, `busy_timeout`, `WAL mode` bật đúng.
- [ ] Migration idempotent, có test trên SQLite tạm thật (`tmp_path`/`:memory:`).
- [ ] Không giữ lock DB khi gọi mạng/API ngoài.
- [ ] Backup/recovery được mô tả và kiểm thử.

## 9. Reference Materials
- [Python `sqlite3` Official Docs](https://docs.python.org/3/library/sqlite3.html)
- [.agents/policies/architecture-standards.md](../../policies/architecture-standards.md)
- [.agents/policies/security-standards.md](../../policies/security-standards.md)
