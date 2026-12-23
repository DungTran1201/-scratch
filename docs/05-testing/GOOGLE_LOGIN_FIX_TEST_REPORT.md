# Google Login & Chrome Sandbox / Profile Lock Fix – Test Report

- **Document ID**: `TR-BR-001`
- **Date**: `2026-12-23`
- **Executed By**: `R08` (QA Engineer)
- **Bug IDs**: `DEF-CHROME-001`, `DEF-CHROME-002`, `DEF-PROFILE-001`
- **Environment**: Windows 10, `.venv` Python `3.12.9`, Google Chrome Stable `159.0.8154.113`, Playwright `1.66.1`, Profile `%LOCALAPPDATA%\ObjectScraper\BrowserProfile`

## 1. Test Execution Summary
| Check | Command | Result |
| --- | --- | --- |
| Ruff lint (`E, F, I, UP, B, SIM, S`) | `.\.venv\Scripts\ruff.exe check src tests` | **PASS** (`All checks passed!`, `EXIT=0`) |
| Mypy strict typing | `.\.venv\Scripts\mypy.exe src` | **PASS** (`Success: no issues found in 52 source files`, `EXIT=0`) |
| Bandit security scan | `.\.venv\Scripts\bandit.exe -r src -ll -q` | **PASS** (`EXIT=0`) |
| Full Pytest Regression Suite | `.\.venv\Scripts\python.exe -m pytest -v --cov=object_scraper --cov-report=term-missing` | **PASS** (`45 passed, 0 failed, 1 warning in 18.05s`, **`89%`** total coverage) |

## 2. Verification of Required Scenarios
| Scenario | Test Location | Result |
| --- | --- | --- |
| Sandbox enforced (`chromium_sandbox=False` rejected, `--no-sandbox` rejected) | `test_sandbox_enforced_and_no_sandbox_flag_rejected` | **PASS** |
| Safe CLI arg sanitization & redaction + `--no-sandbox` detection | `test_sanitize_launch_args_redacts_secrets_and_detects_no_sandbox` | **PASS** |
| True directory ancestry (rejects `BrowserProfile2\Default` prefix spoof) | `test_profile_path_ancestry_rejects_sibling_prefix` | **PASS** |
| Ownership states (`AVAILABLE`, `OWNED_BY_APPLICATION`, `LOCKED_BY_EXTERNAL_PROCESS`) | `test_profile_ownership_states_available_owned_and_external_lock` | **PASS** |
| HealthChecker consistency across Connected / Sandbox-bad / Locked / Disconnected | `test_health_checker_consistency_states` | **PASS** |
| FastAPI `/api/v1/browser/diagnostics` schema & ownership consistency | `test_fastapi_endpoints_openapi_static_and_websocket` | **PASS** |
| E2E Scenario 1: Launch Chrome → Verify Profile Path → Navigate 302 → Capture HTML/XLSX/UI | `test_e2e_browser_001_fastapi_html_chrome_stable_pipeline` | **PASS** |
| E2E Scenario 2: Close session → Relaunch → Reuse profile & persist cookie | `test_e2e_browser_001_fastapi_html_chrome_stable_pipeline` | **PASS** |
| E2E Scenario 3: External `BrowserManager` refused launch & lazy `navigate_and_capture()` without deleting lock | `test_e2e_browser_001_fastapi_html_chrome_stable_pipeline` | **PASS** |
| E2E Scenario 4: Read `chrome://version` `#command_line` → `--no-sandbox` absent (`sandbox_enabled: true`) | `test_e2e_browser_001_fastapi_html_chrome_stable_pipeline` | **PASS** |
| E2E Scenario 5: Manual Google Sign-in by user (`FIX-009`) | Manual verification by `R02` | **PENDING_MANUAL_USER_ACTION** |

## 3. Evidence Artifacts
- [e2e_html_browser_settings.png](evidence/e2e_html_browser_settings.png)
- [e2e_html_dashboard.png](evidence/e2e_html_dashboard.png)
- [e2e_html_products.png](evidence/e2e_html_products.png)
- [GOOGLE_LOGIN_BROWSER_DIAGNOSTIC_REPORT.md](GOOGLE_LOGIN_BROWSER_DIAGNOSTIC_REPORT.md)
