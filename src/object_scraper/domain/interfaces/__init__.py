"""Domain protocols / interfaces separating upper layers from concrete adapters."""

from __future__ import annotations

from typing import Protocol

from object_scraper.domain.models import PageFetchResult, ProductDraft


class HtmlParserProtocol(Protocol):
    """Pure HTML -> ProductDraft extractor (zero network I/O)."""

    def parse(
        self,
        html: str,
        initial_url: str,
        final_url: str,
        http_status: int | None = None,
    ) -> ProductDraft: ...


class BrowserFetcherProtocol(Protocol):
    """Fetches rendered HTML for a validated URL through the configured browser."""

    def fetch_url(self, url: str, *, timeout_ms: int) -> PageFetchResult: ...
