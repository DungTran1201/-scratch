"""Playwright-backed scraper with initial & redirect SSRF checks and error classification."""

from __future__ import annotations

import re

from object_scraper.common.errors import (
    BlockedError,
    PermanentError,
    TransientError,
    UrlValidationError,
)
from object_scraper.common.url_guard import validate_scrape_url
from object_scraper.domain.models import PageFetchResult
from object_scraper.infrastructure.browser.browser_manager import BrowserManager

_CAPTCHA_MARKERS = (
    "cf-challenge",
    "cf-turnstile",
    "g-recaptcha",
    "hcaptcha",
    "verify you are human",
    "captcha-delivery",
)

_TRANSIENT_MSG_MARKERS = (
    "timeout",
    "timed out",
    "net::err_connection_reset",
    "net::err_connection_closed",
    "net::err_network_changed",
    "net::err_timed_out",
)


class PlaywrightScraper:
    """Navigates Google Chrome Stable via BrowserManager and validates redirects safely."""

    def __init__(
        self,
        browser_manager: BrowserManager,
        *,
        allow_localhost: bool = False,
        resolve_dns: bool = True,
        default_timeout_ms: int = 30000,
    ) -> None:
        self.browser_manager = browser_manager
        self.allow_localhost = allow_localhost
        self.resolve_dns = resolve_dns
        self.default_timeout_ms = default_timeout_ms

    def fetch_url(self, url: str, *, timeout_ms: int | None = None) -> PageFetchResult:
        """Validate initial URL, navigate Chrome visibly, validate final redirected URL."""
        validated_initial = validate_scrape_url(
            url,
            allow_localhost=self.allow_localhost,
            resolve_dns=self.resolve_dns,
        )
        effective_timeout = timeout_ms or self.default_timeout_ms
        try:
            result = self.browser_manager.navigate_and_capture(
                validated_initial,
                timeout_ms=effective_timeout,
            )
        except UrlValidationError:
            raise
        except Exception as exc:
            msg = str(exc)
            lowered = msg.lower()
            if any(marker in lowered for marker in _TRANSIENT_MSG_MARKERS):
                raise TransientError(
                    f"Navigation timeout or transient network error: {msg}"
                ) from exc
            if "err_name_not_resolved" in lowered:
                raise PermanentError(f"DNS resolution failed for URL: {validated_initial}") from exc
            raise PermanentError(f"Navigation failed: {msg}") from exc

        # Re-validate final URL after any server/JS redirect to prevent SSRF via redirect.
        validated_final = validate_scrape_url(
            result.final_url,
            allow_localhost=self.allow_localhost,
            resolve_dns=self.resolve_dns,
        )

        status = result.http_status
        if status is not None:
            if status in {429, 500, 502, 503, 504}:
                raise TransientError(f"Target returned retryable HTTP status {status}.")
            if status in {401, 403}:
                raise BlockedError(f"Target denied access (HTTP {status}).")
            if status >= 400:
                raise PermanentError(f"Target returned HTTP error status {status}.")

        html_low = (result.html or "").lower()
        title_low = (result.page_title or "").lower()
        if any(m in html_low for m in _CAPTCHA_MARKERS) or re.search(
            r"\b(captcha|access denied|attention required)\b", title_low
        ):
            raise BlockedError(
                "Website presented a CAPTCHA or anti-bot challenge. "
                "Stopped cleanly without attempting to bypass access controls."
            )

        return PageFetchResult(
            initial_url=validated_initial,
            final_url=validated_final,
            http_status=status,
            html=result.html,
            page_title=result.page_title,
        )
