---
name: security-review
description: Reviews and enforces scraper, persistence, export, Sheets, FastAPI, and HTML/JS frontend security controls (SSRF, secrets, SQLi, DOM XSS, formula injection, path traversal, CORS, robots.txt compliance). Use during P02 design review, P06 security verification, P07 release gate, or whenever touching URLs, HTML, files, or credentials.
metadata:
  version: "2.0"
  phase: "P02-P07"
  owner: "R09"
  source_basis: "adapted-from-awesome-copilot-security-review"
---

# Security Review

## 1. Metadata & Description
- **Skill ID**: `security-review`
- **Primary Roles**: `R09` (Security Reviewer), phối hợp `R04`/`R06`/`R08`
- **Description**: Kiểm tra và kiểm soát rủi ro bảo mật đặc thù của **Object Scraper Dashboard**: SSRF, rò rỉ secrets, SQL injection, XSS từ HTML scraped, formula injection trên Excel/CSV/Sheets, path traversal, và tuân thủ scraping có trách nhiệm.

## 2. Activation Conditions
- **Kích hoạt khi**: review thiết kế (P02), thực hiện Security Testing/Review (P06), trước Release Gate (P07), thêm dependency mới, hoặc thay đổi URL fetcher, HTML parser, SQLite queries, export/sync, auth/secrets, logging.
- **Không kích hoạt khi**: sửa chính tả tài liệu không liên quan mã, dữ liệu, hay bảo mật.

## 3. Responsibilities
- Xác định bề mặt tấn công và kiểm chứng từng biện pháp kiểm soát bảo mật theo `security-standards.md`.
- Phân loại findings (`Critical`/`High`/`Medium`/`Low`) kèm bằng chứng cụ thể và khuyến nghị bản vá.
- Kiểm tra lại (re-review) sau khi R06 sửa lỗi; xác nhận Security Gate (`PASS` / `BLOCK`).

## 4. Inputs
- Mã nguồn `src/`, `frontend/`, `pyproject.toml`, `requirements.txt`, `.gitignore`, `.env.example`.
- `SAD.md`, `DATABASE_DESIGN.md`, kết quả security tests từ R08.
- `.agents/policies/security-standards.md`.

## 5. Execution Steps
1. **SSRF & URL Validation**: kiểm tra allowlist `http`/`https` và chặn loopback/private/link-local/metadata IP (`127/8`, `10/8`, `172.16/12`, `192.168/16`, `169.254.169.254`, `::1`, `fc00::/7`) cho cả URL chính, redirect, và URL ảnh.
2. **Untrusted Content (HTML & Images)**: xác nhận zero `unsafe_allow_html=True` cho dữ liệu scraped, zero `eval`/`exec`/`pickle`; tải ảnh kiểm tra `Content-Type: image/*`, max size, hash filename chống path traversal.
3. **Injection Controls**: 100% SQL parameterized `?` + allowlist cột động; sanitize formula injection (`=`, `+`, `-`, `@`, `\t`, `\r`) hoặc `RAW` mode cho Google Sheets; cấm `shell=True`.
4. **Secrets & Runtime Data Hygiene**: kiểm tra `.gitignore` chặn `.env`, `credentials*.json`, `service-account*.json`, `token*.json`, `*.db`, `*.sqlite*`, `*-wal`, `*-shm`, `data/` runtime, `logs/`, `BrowserProfile/`; kiểm tra `SecretRedactionFilter` hoạt động trên logs & API/UI errors.
5. **Responsible Scraping & Access Controls**: xác nhận `robots.txt` mặc định bật, rate limit/delay hợp lý, và zero logic vượt CAPTCHA/anti-bot/paywall.
6. **Dependency & Reporting**: kiểm tra dependencies thuộc nguồn PyPI chính thức và lập Security Review Report ghi rõ severity, file:line, remediation, trạng thái.

## 6. Outputs
- Security Review Report (`docs/05-testing/SECURITY_REVIEW.md` hoặc phụ lục theo đợt review).
- Rủi ro cần theo dõi bổ sung vào `docs/08-project-management/RISK_REGISTER.md` / `ISSUE_LOG.md`.

## 7. Constraints
- Không tự sửa code nghiệp vụ để che giấu lỗi bảo mật.
- Không đề xuất hoặc triển khai bypass CAPTCHA, WAF hay access control.
- Không chấp nhận finding `Critical`/`High` nếu thiếu quyết định `WAIVED` bằng văn bản của R02 (người dùng).

## 8. Quality Checklist
- [ ] SSRF guard bao phủ URL gốc, redirect và URL ảnh.
- [ ] Zero raw HTML XSS, zero SQLi, zero `shell=True` / `pickle` dữ liệu ngoài.
- [ ] Formula injection guard áp dụng trên CSV, XLSX và Google Sheets.
- [ ] Không lọt secrets, cookies, runtime DB hay logs vào Git.
- [ ] Không có logic vượt CAPTCHA/access control.

## 9. Reference Materials
- [.agents/policies/security-standards.md](../../policies/security-standards.md)
- [.agents/references/upstream/awesome-copilot/security-review.SKILL.md](../../references/upstream/awesome-copilot/security-review.SKILL.md)
- [OWASP CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection)
- [RFC 9309 (robots.txt)](https://www.rfc-editor.org/rfc/rfc9309)
