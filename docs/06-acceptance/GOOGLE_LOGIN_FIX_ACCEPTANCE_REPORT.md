# Google Login & Chrome Sandbox / Profile Lock Fix – Acceptance Report

- **Document ID**: `ACC-BR-001`
- **Date**: `2026-12-23`
- **Prepared By**: `R11` (Acceptance Reviewer — single-agent stage-based switching)
- **Final Approval Authority**: **`R02` (Human Product Owner — Người dùng)**
- **Overall Status**: **`TECHNICAL_FIX_VERIFIED — PENDING_MANUAL_GOOGLE_LOGIN`** *(không tự chuyển `FIXED` cho `DEF-CHROME-002` khi người dùng chưa xác nhận đăng nhập Google thủ công)*

## 1. Three Distinct Conditions (Never Conflated)
1. **Chrome Connected**: **`PASS`** (`Connected`, `active_context=true`, `Chrome 159.0.8154.113`, `...\ObjectScraper\BrowserProfile\Default`)
2. **Chrome Sandbox Enabled**: **`PASS`** (`chromium_sandbox=True`, `chrome://version` xác nhận `has_no_sandbox_flag=false`, `sandbox_enabled=true`)
3. **Google Sign-in Successful**: **`PENDING_MANUAL_USER_ACTION`** *(người dùng phải tự đăng nhập Google thủ công để kiểm chứng `DEF-CHROME-002`)*

## 2. Acceptance Criteria (`FIX-001` .. `FIX-014`)
| ID | Acceptance Condition | Status | Evidence |
| --- | --- | --- | --- |
| `FIX-001` | Chrome không còn cảnh báo unsupported `--no-sandbox` | `VERIFIED` | `chrome://version` `#command_line`: `has_no_sandbox_flag=false` |
| `FIX-002` | Chromium sandbox được bật và xác minh | `VERIFIED` | `chromium_sandbox=True` + `test_sandbox_enforced_and_no_sandbox_flag_rejected` |
| `FIX-003` | Chrome Stable khởi chạy bình thường | `VERIFIED` | `E2E-BROWSER-001` (`159.0.8154.113`) |
| `FIX-004` | Đúng automation User Data Directory | `VERIFIED` | `C:\Users\PC\AppData\Local\ObjectScraper\BrowserProfile\Default` (`is_path_within_dir`) |
| `FIX-005` | Không ảnh hưởng personal Chrome profiles | `VERIFIED` | `test_personal_chrome_user_data_dir_is_blocked` |
| `FIX-006` | Browser Manager nhận diện đúng session ownership | `VERIFIED` | `lock_state=OWNED_BY_APPLICATION` / `LOCKED_BY_EXTERNAL_PROCESS` / `AVAILABLE` |
| `FIX-007` | Không báo external lock đối với session do ứng dụng sở hữu | `VERIFIED` | `profile_locked=false` khi `active_context=true` (`diagnostics` + `e2e_html_browser_settings.png`) |
| `FIX-008` | External profile lock được xử lý an toàn | `VERIFIED` | Second `BrowserManager.launch()` & `navigate_and_capture()` both refused without deleting lock |
| `FIX-009` | Google manual sign-in được kiểm tra thực tế | `PENDING_MANUAL_USER_ACTION` | Chờ `R02` đăng nhập thủ công |
| `FIX-010` | Nếu Google vẫn từ chối, nguyên nhân và fallback được ghi rõ | `VERIFIED` | [GOOGLE_LOGIN_BROWSER_DIAGNOSTIC_REPORT.md](../05-testing/GOOGLE_LOGIN_BROWSER_DIAGNOSTIC_REPORT.md) (Strategy B CDP caveats + OAuth 2.0 Desktop Flow for Sheets) |
| `FIX-011` | Chrome navigation và HTML extraction vẫn hoạt động | `VERIFIED` | `E2E-BROWSER-001` (`/old-chair` → `/product/ergonomic-chair`, UTF-8 XLSX) |
| `FIX-012` | Browser restart vẫn giữ persistent profile | `VERIFIED` | Cookie `os_persist_test=ok_v01` survived close & relaunch |
| `FIX-013` | Unit, Integration và Regression tests đạt yêu cầu | `VERIFIED` | `45/45 passed` (`89%` coverage), `mypy`/`bandit`/`ruff` pass |
| `FIX-014` | Dashboard hiển thị diagnostics chính xác | `VERIFIED` | [e2e_html_browser_settings.png](../05-testing/evidence/e2e_html_browser_settings.png) |

## 3. Required User Action
1. Mở `/pages/browser-settings.html` → nhấn **Launch Chrome** → xác nhận **Sandbox Status** = `Enabled (verified: --no-sandbox absent)` và không còn banner cảnh báo `--no-sandbox` trong Chrome.
2. Thử đăng nhập tài khoản Google thủ công trong cửa sổ Chrome đó.
3. Phản hồi lại kết quả:
   - **Nếu thành công**: giữ nguyên Strategy A (Sandboxed Playwright Chrome) và phê duyệt `FIX-009` / `R02`.
   - **Nếu Google vẫn báo `"This browser or app may not be secure"`**: cho biết để đánh giá Strategy B (subprocess Chrome Stable + localhost-only CDP) hoặc chuyển sang **Google OAuth 2.0 Desktop Flow** cho Google Sheets API.
