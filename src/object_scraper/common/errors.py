"""Shared exception taxonomy classifying transient vs permanent failures."""

from __future__ import annotations


class ObjectScraperError(Exception):
    """Base error for all Object Scraper Dashboard failures."""

    error_type: str = "permanent"


class TransientError(ObjectScraperError):
    """Retryable temporary error (timeouts, HTTP 429/5xx, SQLite busy)."""

    error_type = "transient"


class PermanentError(ObjectScraperError):
    """Non-retryable error (invalid input, HTTP 400/401/403/404, schema violation)."""

    error_type = "permanent"


class BlockedError(ObjectScraperError):
    """Target website blocked automation, returned CAPTCHA, or denied access."""

    error_type = "blocked"


class ConfigurationError(PermanentError):
    """Invalid or missing required configuration."""


class UrlValidationError(PermanentError):
    """Invalid URL syntax or blocked by SSRF guard."""


class BrowserError(ObjectScraperError):
    """General failure communicating with Google Chrome via Playwright."""


class ChromeNotFoundError(BrowserError, PermanentError):
    """Google Chrome Stable executable could not be found."""


class BrowserProfileLockError(BrowserError, TransientError):
    """Configured persistent browser profile directory is locked by another process."""


class SheetsError(ObjectScraperError):
    """Failure interacting with Google Sheets API / gspread."""


class SheetsNotConfiguredError(SheetsError, PermanentError):
    """Google Sheets integration is not configured yet (optional feature)."""
