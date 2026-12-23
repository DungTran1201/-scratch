# API Specification – Object Scraper Dashboard V0.1

- **Base URL**: `http://127.0.0.1:8000`
- **Live OpenAPI Schema**: `/openapi.json` · **Swagger UI**: `/docs`
- **WebSocket Endpoint**: `/ws/events`

## 1. REST Endpoints (`/api/v1`)

| Group | Method | Path | Purpose | Status Codes |
| --- | --- | --- | --- | --- |
| System | `GET` | `/api/v1/system/health` | Liveness check | `200` |
| System | `GET` | `/api/v1/system/info` | Runtime stack, profile path, Sheets status | `200` |
| System | `GET` | `/api/v1/system/logs` | Redacted logs (`job_id`, `level`, `limit`) | `200` |
| Browser | `GET` | `/api/v1/browser/status` | Cached/offline non-blocking Chrome health | `200` |
| Browser | `GET` | `/api/v1/browser/config` | Configured isolated profile metadata | `200` |
| Browser | `POST` | `/api/v1/browser/detect` | Detect installed Google Chrome Stable & version | `200` |
| Browser | `POST` | `/api/v1/browser/initialize` | Create/validate isolated profile dir & lock | `200` |
| Browser | `POST` | `/api/v1/browser/launch` | Launch real Chrome Stable + verify `chrome://version` | `200` |
| Browser | `POST` | `/api/v1/browser/close` | Close managed Chrome context cleanly | `200` |
| Browser | `POST` | `/api/v1/browser/verify` | Verify active `#profile_path` via `chrome://version` | `200` |
| Browser | `POST` | `/api/v1/browser/diagnostics` | Full detection + config + health JSON | `200` |
| Scraping | `POST` | `/api/v1/scraping/jobs` | Validate URLs (SSRF) & queue background job | `202`, `400` |
| Scraping | `GET` | `/api/v1/scraping/jobs` | List scraping jobs | `200` |
| Scraping | `GET` | `/api/v1/scraping/jobs/{job_id}` | Job details, items (`initial_url`→`final_url`), logs | `200`, `404` |
| Scraping | `POST` | `/api/v1/scraping/jobs/{job_id}/cancel` | Cancel running/pending job | `200`, `404` |
| Scraping | `POST` | `/api/v1/scraping/jobs/{job_id}/retry` | Retry transient (or `include_permanent=true`) | `200`, `404` |
| Products | `GET` | `/api/v1/products` | Search, filter, sort, paginate catalog | `200` |
| Products | `GET` | `/api/v1/products/{product_id}` | Full product detail, images, attribute sources | `200`, `404` |
| Products | `DELETE` | `/api/v1/products/{product_id}` | Delete product record | `204`, `404` |
| Dashboard | `GET` | `/api/v1/dashboard/summary` | KPI counts, success rate, browser status | `200` |
| Dashboard | `GET` | `/api/v1/dashboard/activities` | Recent redacted activities | `200` |
| Exports | `GET` | `/api/v1/exports/products/csv` | UTF-8 BOM CSV download (formula-safe) | `200` |
| Exports | `GET` | `/api/v1/exports/products/xlsx` | Multi-sheet XLSX download (formula-safe) | `200` |
| Exports | `GET` | `/api/v1/exports/images/csv` | Product image URLs CSV | `200` |
| Exports | `GET` | `/api/v1/exports/jobs/csv` | Scraping jobs report CSV | `200` |
| Sheets | `GET` | `/api/v1/integrations/google-sheets/status` | Config & configured boolean | `200` |
| Sheets | `PUT` | `/api/v1/integrations/google-sheets/config` | Save local Sheets settings | `200` |
| Sheets | `POST` | `/api/v1/integrations/google-sheets/test` | Verify service-account connection | `200` |
| Sheets | `POST` | `/api/v1/integrations/google-sheets/sync` | Idempotent upsert (`?force=true` full resync) | `200` |
| Sheets | `GET` | `/api/v1/integrations/google-sheets/history` | Sync run history | `200` |

## 2. WebSocket Event Envelope (`/ws/events`)
```json
{
  "event_id": "uuid4",
  "seq": 12,
  "type": "scraping.job.progress",
  "timestamp": "2026-12-23T09:46:06Z",
  "payload": {"job_id": 1, "completed_items": 1, "failed_items": 0}
}
```
Supported event types: `system.notification`, `system.pong`, `browser.status.changed`, `scraping.job.created`, `scraping.job.started`, `scraping.job.progress`, `scraping.job.completed`, `scraping.job.failed`.
