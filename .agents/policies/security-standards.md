# Security Standards Policy

- **Policy ID**: `POL-SEC-001`
- **Status**: `MANDATORY`
- **Applies To**: Toàn bộ mã nguồn, cấu hình, dữ liệu, xuất file, tích hợp ngoài và tài liệu

## Rules

1. **SSRF Protection**: Mọi URL sản phẩm, HTTP redirect, và URL ảnh **phải** qua allowlist scheme (`http`/`https`) và chặn loopback/private/link-local/cloud metadata IP (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.169.254`, `::1`, `fc00::/7`). Chỉ cho phép localhost khi cờ dev/test `SCRAPER_ALLOW_LOCALHOST_FOR_TESTS=true` được bật tường minh ngoài production.
2. **Untrusted HTML & Images**:
   - Cấm `innerHTML`, `outerHTML`, `document.write` để render HTML scraped từ website ngoài trên frontend (chống DOM XSS).
   - Cấm `eval`, `exec`, `pickle` trên dữ liệu không tin cậy.
   - Tải ảnh bắt buộc xác minh `Content-Type: image/*`, giới hạn dung lượng (`SCRAPER_MAX_IMAGE_BYTES`), và lưu bằng tên file hash SHA-256 + extension an toàn (chống path traversal).
3. **Injection Defenses**:
   - SQLite: 100% parameterized queries (`?`); whitelist tên cột động.
   - CSV/XLSX/Google Sheets: vô hiệu hóa công thức bắt đầu bằng `=`, `+`, `-`, `@`, `\t`, `\r` (prefix `'` cho text hoặc `RAW` mode trên Google Sheets).
   - Subprocess: cấm `shell=True`.
4. **Secrets & Privacy Hygiene**:
   - Cấm commit `.env`, `credentials*.json`, `service-account*.json`, `token*.json`, `*.pem`, `*.key`, cookies/storage states, DB runtime, `BrowserProfile`, hoặc logs.
   - Mọi logs và thông báo lỗi trên UI **phải** đi qua redaction cho token, key, cookie, `Authorization` header.
   - Dùng scope Google API tối thiểu (`spreadsheets`; thêm `drive.file` chỉ khi thật sự cần).
5. **Responsible Scraping Compliance**:
   - Tôn trọng `robots.txt` mặc định (`SCRAPER_RESPECT_ROBOTS_TXT=true`), áp dụng rate limit và per-domain delay.
   - **Cấm tuyệt đối** xây dựng cơ chế vượt CAPTCHA, anti-bot challenge, WAF, paywall, hoặc bypass access control. Khi gặp chặn, đánh dấu `blocked` và dừng URL.
6. **Severity Gate**: Mọi finding `Critical` hoặc `High` đều chặn Release Gate cho tới khi được khắc phục và re-review (hoặc có `WAIVED` bằng văn bản của `R02`).
