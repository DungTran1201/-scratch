# Issue Log – Object Scraper Dashboard

- **Document ID**: `PM-ISS-001`
- **Status**: `ACTIVE`
- **Last Updated**: `2026-12-23`
- **Owner**: `R01` (Orchestrator)

| Issue ID | Title | Type | Severity | Owner | Status | Notes / Resolution |
| --- | --- | --- | --- | --- | --- | --- |
| `ISS-001` | `.gitignore` thiếu pattern DB/credentials/logs | Security/Config | `LOW` | `R01` | `CLOSED` | Đã bổ sung cuối `.gitignore` trong P01 (2026-12-23). |
| `ISS-002` | `pytest.exe` toàn cục trỏ về Python 3.8 | Environment | `MEDIUM` | `R01` | `OPEN` | Giảm thiểu bằng quy tắc bắt buộc `.venv` + `python -m pytest` (`POL-CODE-001`, `POL-TEST-001`). Chờ tạo `.venv` ở P04. |
| `ISS-003` | Chưa có công cụ `mmdc` (Mermaid CLI) để render ảnh trực quan biểu đồ | Tooling | `LOW` | `R10` | `OPEN` | Kiểm tra cú pháp Mermaid bằng script Python validator tại P10; render ảnh sẽ kiểm tra thêm nếu cài `mmdc` sau. |
| `ISS-004` | Ngưỡng coverage/performance/poll interval chưa được `R02` phê duyệt | Governance | `LOW` | `R02` | `OPEN` | Đang để nhãn `PROPOSED` trong `quality-gates.yaml` và `TEST_STRATEGY.md`. |
| `DEF-CHROME-001` | Playwright tự thêm `--no-sandbox` khi chưa truyền `chromium_sandbox=True` | Bug/Security | `HIGH` | `R14` | `FIXED_PENDING_ACCEPTANCE` | Đã bật `chromium_sandbox=True` + validate launch args + verify `chrome://version` (`has_no_sandbox_flag: false`). |
| `DEF-CHROME-002` | Google Sign-in báo `"This browser or app may not be secure"` | Bug/Auth | `HIGH` | `R14` / `R02` | `IN_REVIEW` | Đã loại bỏ `--no-sandbox` (Strategy A); còn chờ người dùng đăng nhập thủ công xác minh. Playwright vẫn đặt `navigator.webdriver=true`. |
| `DEF-PROFILE-001` | Diagnostics báo `profile_locked=true` khi app sở hữu session + `navigate_and_capture()` bỏ qua lock check + path prefix check lỏng | Bug/Backend | `MEDIUM` | `R13` / `R14` | `FIXED_PENDING_ACCEPTANCE` | Đã thêm `ProfileLockState`, `_owned_active`, `_launch_unlocked_session()`, và `is_path_within_dir()`. |
