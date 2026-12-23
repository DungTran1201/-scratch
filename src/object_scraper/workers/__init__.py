"""Worker Layer (background scraping runner, concurrency, retry backoff, cancellation).

Runs playwright.sync_api off the FastAPI event loop and reports progress via SQLite and events.
Allowed imports: application, domain, infrastructure, monitoring, config, common.
Forbidden imports: fastapi (API).
"""
