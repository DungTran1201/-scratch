# Google Login & Browser Sandbox Diagnostic Report

- **Document ID**: `DIAG-BR-001`
- **Date**: `2026-12-23`
- **Roles**: `R01` (Orchestrator), `R04` (Solution Architect), `R09` (Security Reviewer), `R14` (Browser Automation Engineer)
- **Bug IDs**: `DEF-CHROME-001`, `DEF-CHROME-002`, `DEF-PROFILE-001`

## 1. Environment & Live Evidence (Captured Before Fix)

| Field | Observed Value |
| --- | --- |
| Chrome Executable | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| Chrome Version | `159.0.8154.113 (Official Build) (64-bit) (cohort: Stable)` |
| Playwright Version | `1.66.1` (`playwright.sync_api`) |
| Configured User Data Dir | `C:\Users\PC\AppData\Local\ObjectScraper\BrowserProfile` |
| Reported `chrome://version` Profile Path | `C:\Users\PC\AppData\Local\ObjectScraper\BrowserProfile\Default` |
| Lock Artifacts While Open | `['lockfile']` |
| Lock Artifacts After Close | `[]` |

## 2. Root Cause Analysis

### `DEF-CHROME-001` – Unsupported `--no-sandbox` Flag (CONFIRMED)
- **Source**: `src/object_scraper/infrastructure/browser/launcher.py` did not pass `chromium_sandbox=True` to `pw.chromium.launch_persistent_context(...)`.
- **Empirical Proof (Pre-Fix `chrome://version` `#command_line`)**:
  - `BEFORE_HAS_NO_SANDBOX: True`
  - Flag `--no-sandbox` was automatically injected by Playwright (`--disable-sync --do-not-de-elevate --no-sandbox --no-first-run --no-default-browser-check --user-data-dir="C:\Users\PC\AppData\Local\ObjectScraper\BrowserProfile" --remote-debugging-pipe ...`).
- **Empirical Proof (With `chromium_sandbox=True`)**:
  - `AFTER_HAS_NO_SANDBOX: False`
  - Google Chrome Stable `159.0.8154.113` launched cleanly with sandbox enabled and the exact same profile path (`...\ObjectScraper\BrowserProfile\Default`).
- **Root Cause**: Playwright's Python launcher defaults to disabling Chromium sandbox (`chromium_sandbox=False`) unless explicitly enabled.

### `DEF-CHROME-002` – Google Sign-in Rejection (`"This browser or app may not be secure"`) (MULTI-FACTOR ANALYSIS)
Removing `--no-sandbox` eliminates the browser's security warning banner, **but Google Sign-in risk detection evaluates multiple signals**, not just `--no-sandbox`:
1. **Unsupported flag `--no-sandbox`** (confirmed present pre-fix; eliminated by Strategy A).
2. **Playwright automation mode** (confirmed present even with `chromium_sandbox=True`):
   - `navigator.webdriver === true`
   - `--remote-debugging-pipe`
   - `--disable-extensions`, `--disable-sync`, `--disable-infobars`, `--password-store=basic`, `--use-mock-keychain`, `--enable-features=CDPScreenshotNewSurface,SkipListAccountsWithoutGaiaCookies`, `--unsafely-disable-devtools-self-xss-warnings`.
3. **Browser profile integrity & Chrome policies**: No lock corruption observed (`lockfile` disappears cleanly on close); no custom enterprise policy verified blocking sign-in.
4. **Honesty Note**: Agent MUST NOT attempt Google login on the user's behalf, and MUST NOT use prohibited workarounds (`undetected-chromedriver`, stealth plugins, patching Chrome binary, spoofing `navigator.webdriver`, fingerprint spoofing, or stealing personal Chrome cookies).
5. **Recommended Alternatives if Google Still Rejects Strategy A**:
   - **Strategy B (Evaluation only if needed)**: Launch regular Google Chrome Stable via subprocess with isolated `--user-data-dir`, no `--no-sandbox`, localhost-only CDP endpoint, and attach Playwright via `connect_over_cdp()` *(note: Chrome 136+ restrictions and reduced CDP protocol compatibility; Google may still reject CDP sessions)*.
   - **Google Sheets API Alternative**: Use **Google OAuth 2.0 Desktop Application Flow** in the user's default system browser with localhost callback and store token securely outside Git — avoids signing into Google inside automation Chrome altogether.

### `DEF-PROFILE-001` – False Profile Lock Diagnostics & Unchecked Lazy Launch (CONFIRMED)
1. **Missing Ownership Awareness**:
   - `BrowserProfileManager.check_lock()` and `get_info()` checked `lockfile` / `Singleton*` without knowing whether `BrowserManager`'s active session already owned the profile.
   - Result: while Chrome was actively running under `BrowserManager`, `POST /api/v1/browser/diagnostics` reported contradictory values: `profile_locked: true`, `health.status: "Connected"`, `active_context: true`.
2. **Unchecked Lazy Launch in `navigate_and_capture()`**:
   - When `not self._session.is_active`, `BrowserManager.navigate_and_capture()` called `self.launcher.launch()` directly **without** calling `check_lock()` / ownership checks, unlike `BrowserManager.launch()`.
3. **Fragile Prefix Match in `BrowserHealthChecker.check()`**:
   - Used `_normalize_win_path(verified_path).startswith(_normalize_win_path(info.profile_dir))` instead of true directory ancestry (`Path.resolve()` + `os.path.normcase()` + `is_relative_to()`), risking false matches like `BrowserProfile2\Default` matching `BrowserProfile`.

## 3. Resolution Plan
1. **Strategy A (Implement Now)**: Set `chromium_sandbox=True` explicitly in `BrowserLauncher` with zero fallback to unsandboxed mode; capture & sanitize `chrome://version` `#command_line` to verify `--no-sandbox` is absent.
2. **Ownership State Machine**: Add `ProfileLockState` (`AVAILABLE`, `OWNED_BY_APPLICATION`, `LOCKED_BY_EXTERNAL_PROCESS`, `UNKNOWN`), track thread-safe `_owned_active` in `BrowserManager`, unify launch path through `_launch_unlocked_session()`, and switch path check to true Windows case-insensitive directory ancestry.
3. **Diagnostics & UI**: Surface `lock_state`, `profile_locked` (external conflict only), `sandbox_enabled`, `has_no_sandbox_flag`, `launch_args` (sanitized), `last_verified_at`, and read-only external Chrome PID detection in API & Browser Settings page.
4. **Manual Verification**: Ask `R02` (user) to test manual Google Sign-in in the sandboxed Chrome window before marking `DEF-CHROME-002` / `FIX-009` as resolved.
