# Data Directory

Thư mục này chứa dữ liệu runtime cục bộ (DB SQLite, file export, ảnh tải về) và bị `.gitignore` bỏ qua **ngoại trừ** `data/README.md` và `data/samples/`.
- `data/samples/`: chỉ lưu file dữ liệu mẫu nhỏ đã sanitize (không PII, không credentials) phục vụ phát triển và kiểm thử.
- Không commit file `*.db`, `*.sqlite*`, `*.db-wal`, `*.db-shm`, dữ liệu khách hàng hoặc ảnh bản quyền chưa được phép.
