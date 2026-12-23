"""Unit tests for URL validation, SSRF defense, sanitization, and logging redaction."""

from __future__ import annotations

import logging

import pytest

from object_scraper.common.errors import UrlValidationError
from object_scraper.common.sanitizers import (
    redact_secrets,
    safe_filename,
    sanitize_spreadsheet_cell,
    truncate_utf8_bytes,
)
from object_scraper.common.url_guard import canonicalize_url, validate_scrape_url
from object_scraper.monitoring.logging_setup import SecretRedactionFilter


@pytest.mark.unit
@pytest.mark.security
@pytest.mark.parametrize(
    "bad_url",
    [
        "",
        "   ",
        "ftp://example.com/file",
        "file:///etc/passwd",
        "javascript:alert(1)",
        "http://127.0.0.1/admin",
        "http://localhost:8000/",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/internal",
        "http://192.168.1.10/router",
        "http://172.16.5.4/private",
        "http://[::1]/loopback",
        "https://user:pass@example.com/item",
        "https://example.com/ok\r\nInjected: 1",
    ],
)
def test_validate_scrape_url_blocks_invalid_and_ssrf(bad_url: str) -> None:
    with pytest.raises(UrlValidationError):
        validate_scrape_url(bad_url, allow_localhost=False, resolve_dns=False)


@pytest.mark.unit
def test_validate_scrape_url_allows_public_and_opt_in_localhost() -> None:
    assert (
        validate_scrape_url("https://example.com/product/123") == "https://example.com/product/123"
    )
    assert (
        validate_scrape_url("http://127.0.0.1:8765/item", allow_localhost=True)
        == "http://127.0.0.1:8765/item"
    )
    with pytest.raises(UrlValidationError):
        validate_scrape_url("http://169.254.169.254/meta", allow_localhost=True)


@pytest.mark.unit
def test_canonicalize_url_strips_tracking_and_fragment() -> None:
    u1 = "https://Example.com:443/p/chair/?utm_source=fb&b=2&a=1&fbclid=xyz#reviews"
    u2 = "https://example.com/p/chair?a=1&b=2"
    assert canonicalize_url(u1) == canonicalize_url(u2)


@pytest.mark.unit
@pytest.mark.security
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("=CMD|' /C calc'!A0", "'=CMD|' /C calc'!A0"),
        ("+SUM(1,2)", "'+SUM(1,2)"),
        ("-1+1", "'-1+1"),
        ("@HYPERLINK('x')", "'@HYPERLINK('x')"),
        ("\t=1", "'\t=1"),
        ("Normal Vietnamese: Ghế gỗ sồi", "Normal Vietnamese: Ghế gỗ sồi"),
        (42, 42),
        (3.14, 3.14),
        (None, ""),
    ],
)
def test_sanitize_spreadsheet_cell(raw: object, expected: object) -> None:
    assert sanitize_spreadsheet_cell(raw) == expected


@pytest.mark.unit
@pytest.mark.security
def test_redact_secrets_and_log_filter() -> None:
    sample = "Authorization: Bearer super_secret_token_999 api_key=abc12345"
    redacted = redact_secrets(sample)
    assert "super_secret_token_999" not in redacted
    assert "abc12345" not in redacted
    assert "[REDACTED]" in redacted

    filt = SecretRedactionFilter()
    rec = logging.LogRecord("test", logging.INFO, __file__, 1, "token=%s", ("my-secret-xyz",), None)
    assert filt.filter(rec) is True
    assert "my-secret-xyz" not in rec.getMessage()


@pytest.mark.unit
def test_truncate_utf8_and_safe_filename() -> None:
    clipped, orig, digest = truncate_utf8_bytes("Ghế gỗ " * 50, max_bytes=30)
    assert orig > 30
    assert len(clipped.encode("utf-8")) <= 30
    assert len(digest) == 64
    assert safe_filename("../../evil file!.xlsx") == "evil_file_.xlsx"
