# Sequence Diagram – Scraping Job Management

- **Diagram ID**: `DIAG-SEQ-001`
- **Category**: `sequence`
- **Mermaid Type**: `sequenceDiagram`
- **Linked Artifacts**: `FR-006`, `UC-004`, `ADR-0004`
- **Owner**: `R04` (Solution Architect)
- **Last Updated**: `2026-12-23`
- **Sync Status**: `CURRENT`

## Purpose
Minh họa tương tác thời gian thực giữa Operator, HTML/JS Dashboard, FastAPI, WebSocketHub, Worker Thread, Playwright/BS4 và SQLAlchemy/SQLite WAL khi tạo, theo dõi, hủy và retry một scraping job.

## Diagram

```mermaid
sequenceDiagram
    actor Op as Operator
    participant UI as Scraping Manager (HTML/JS)
    participant API as FastAPI (/api/v1/scraping)
    participant App as ScrapingService
    participant DB as SQLAlchemy / SQLite WAL
    participant Wk as ScrapingWorker Thread
    participant PW as BrowserManager (Playwright + BS4)
    participant WS as WebSocketHub (/ws/events)

    Op->>UI: Paste URLs & click "Start Scraping Job"
    UI->>API: POST /api/v1/scraping/jobs
    API->>App: validate_urls() (SSRF guard) & create_and_start_job()
    App->>DB: INSERT scraping_jobs (PENDING) & scraping_job_items
    App->>WS: emit scraping.job.created
    App->>Wk: start_job(job_id)
    API-->>UI: 202 Accepted JobDetailResponse

    Wk->>WS: emit scraping.job.started
    loop For each PENDING item in job
        Wk->>DB: UPDATE item status = RUNNING
        Wk->>PW: navigate_and_capture(url, timeout)
        alt Extraction succeeded
            PW-->>Wk: PageFetchResult (initial_url, final_url, html)
            Wk->>DB: UPSERT products & product_images + item = COMPLETED
        else Transient error (timeout / 429 / 5xx)
            PW-->>Wk: TransientError
            Wk->>DB: Retry backoff or FAILED (error_type=transient)
        else Permanent / SSRF / CAPTCHA blocked
            PW-->>Wk: PermanentOrBlockedError
            Wk->>DB: FAILED (permanent) or BLOCKED (no retry)
        end
        Wk->>WS: emit scraping.job.progress
    end
    Wk->>WS: emit scraping.job.completed / failed

    Note over UI,WS: Nếu WebSocket đứt kết nối, ws-client.js tự reconnect và fallback REST polling 3s.

    opt Operator clicks "Retry Transient"
        Op->>UI: Retry failed items (job_id)
        UI->>API: POST /api/v1/scraping/jobs/{id}/retry
        API->>App: reset eligible transient failed items -> PENDING
        App->>Wk: start_job(job_id)
    end
```

## Notes
- Không giữ transaction SQLite mở khi `navigate_and_capture` đang chờ trình duyệt/mạng.
- Khi FastAPI restart, `recover_interrupted_jobs()` chuyển job kẹt `RUNNING` về `FAILED` kèm hướng dẫn Retry.
