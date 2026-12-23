# ADR-0001: Installed Google Chrome Stable with Dedicated Persistent Profile

- **ADR ID**: `ADR-0001`
- **Status**: `ACCEPTED` *(Theo chỉ thị bằng văn bản của R02 – Người dùng)*
- **Date**: `2026-12-23`
- **Owner**: `R04` (Solution Architect) | **Approver**: `R02` (Product Owner)
- **Related Requirements**: `FR-001`, `NFR-002`, `AC-BR-001`..`AC-BR-010`, `E2E-BROWSER-001`

## 1. Context
Thiết lập môi trường ban đầu (`OPS-ENV-001`) đã cài đặt Playwright-managed Chromium. Tuy nhiên, đặc tả MVP V0.1 yêu cầu bắt buộc sử dụng **Google Chrome Stable thật đã cài trên máy** (`C:\Program Files\Google\Chrome\Application\chrome.exe`, version `159.0.8154.113`) kèm persistent automation profile riêng (`%LOCALAPPDATA%\ObjectScraper\BrowserProfile`), hiển thị cửa sổ trình duyệt thật và không tự ý fallback sang Chromium bundled hay chạm profile cá nhân.

## 2. Decision
Sử dụng Playwright `launch_persistent_context(user_data_dir=configured_profile_dir, executable_path=detected_chrome_exe, headless=False)` với **Installed Google Chrome Stable** đã phát hiện qua đường dẫn chuẩn/Registry Windows. Cấm fallback ngầm sang bundled Chromium hoặc profile Chrome cá nhân.

## 3. Alternatives Considered
| Option | Pros | Cons | Rejection Rationale |
| --- | --- | --- | --- |
| Bundled Playwright Chromium | Dễ tái lập giữa các máy | Không đúng yêu cầu `AC-BR-001`/`E2E-BROWSER-001` dùng Chrome Stable thật | Vi phạm chỉ thị R02 |
| Default personal Chrome User Data Dir | Có sẵn phiên đăng nhập | Xung đột lock với Chrome cá nhân, rủi ro lộ cookie cá nhân, Chrome/Playwright chặn remote debugging trên default dir | Rủi ro bảo mật và không an toàn |

## 4. Consequences
- **Positive**: Cô lập hoàn toàn session automation, giữ cookies/localStorage qua các lần chạy, xác minh được Profile Path qua `chrome://version`.
- **Negative / Trade-offs**: Nếu máy đích chưa cài Chrome Stable, tính năng browser sẽ báo `BLOCKED` rõ ràng thay vì tự tải Chromium.

## 5. Follow-up Actions
Cập nhật `ChromeDetector`, `BrowserProfileManager`, `BrowserLauncher`, `BrowserHealthChecker`, `DECISION_LOG.md`, và `E2E-BROWSER-001`.
