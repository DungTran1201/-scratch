# Browser Automation Sequence Diagram

- **Diagram ID**: `DIAG-SEQ-002`
- **Category**: `sequence`
- **Mermaid Type**: `sequenceDiagram`
- **Linked Artifacts**: `FR-001`, `AC-BR-001`..`AC-BR-008`, `E2E-BROWSER-001`, `ADR-0001`, `ADR-0002`, `ADR-0004`
- **Owner**: `R04` (Solution Architect)
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Minh họa luồng khởi chạy **Google Chrome Stable** thật với persistent profile cô lập từ **HTML Browser Settings Page** qua **FastAPI** và dedicated command thread, kèm cache health không block polling.

## Diagram

```mermaid
sequenceDiagram
    actor Op as Operator
    participant UI as Browser Settings (HTML/JS)
    participant API as FastAPI (/api/v1/browser/launch)
    participant SVC as BrowserService
    participant BM as BrowserManager (Command Thread)
    participant DET as ChromeDetector & ProfileMgr
    participant CH as Google Chrome Stable
    participant WS as WebSocketHub (/ws/events)

    Op->>UI: Click "Launch Chrome"
    UI->>API: POST /api/v1/browser/launch
    API->>SVC: launch(verify_via_version_page=True)
    SVC->>BM: enqueue(LAUNCH)
    BM->>DET: detect_executable() & ensure_profile_dir()
    alt Chrome missing or profile locked
        DET-->>BM: BrowserError (actionable hint)
        BM->>BM: cache_health(ERROR/LOCKED)
        BM-->>SVC: BrowserHealth (no random fallback)
    else Ready
        BM->>CH: launch_persistent_context(exe, user_data_dir, headless=False)
        CH-->>BM: Active BrowserContext (visible window)
        BM->>CH: open chrome://version in temp tab
        CH-->>BM: profile_path & version
        BM->>BM: cache_health(Connected)
        BM-->>SVC: BrowserHealth (verified_profile_path)
    end
    SVC->>WS: publish browser.status.changed
    API-->>UI: 200 JSON BrowserStatusResponse
```

## Notes
- Mọi thao tác Playwright `sync_api` đều thực thi trong duy nhất thread của `BrowserManager`.
- `GET /api/v1/browser/status` trả cached snapshot hoặc offline check tức thì, tránh deadlock khi owner thread đang điều hướng.
