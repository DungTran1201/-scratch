"""Sanitization helpers for logs, spreadsheet formula defense, and bounded text."""

from __future__ import annotations

import hashlib
import re
from typing import Any

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")

_SECRET_PATTERNS = [
    re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+)[^\s,;\"']+"),
    re.compile(r"(?i)((?:api[_-]?key|token|secret|password|cookie)\s*[:=]\s*)[^\s,;\"']+"),
    re.compile(r"ya29\.[A-Za-z0-9._-]+"),
    re.compile(r"AIza[0-9A-Za-z_-]{30,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
]


def redact_secrets(text: str) -> str:
    """Redact common tokens, credentials, and Authorization headers from text."""
    result = text
    for pat in _SECRET_PATTERNS:
        if pat.groups >= 1:
            result = pat.sub(r"\1[REDACTED]", result)
        else:
            result = pat.sub("[REDACTED]", result)
    return result


def sanitize_spreadsheet_cell(value: Any) -> Any:
    """Prevent CSV/XLSX/Google Sheets formula injection on untrusted strings.

    Numeric types (int/float/bool) are preserved; strings starting with formula
    triggers (=, +, -, @, tab, CR) are prefixed with a leading single quote.
    """
    if value is None:
        return ""
    if isinstance(value, bool | int | float):
        return value
    text = str(value)
    if text and text[0] in _FORMULA_PREFIXES:
        return "'" + text
    return text


def truncate_utf8_bytes(text: str, max_bytes: int) -> tuple[str, int, str]:
    """Truncate text cleanly at UTF-8 byte boundary and return (truncated, orig_bytes, sha256)."""
    encoded = text.encode("utf-8", errors="replace")
    orig_len = len(encoded)
    digest = hashlib.sha256(encoded).hexdigest()
    if orig_len <= max_bytes:
        return text, orig_len, digest
    clipped = encoded[:max_bytes].decode("utf-8", errors="ignore")
    return clipped, orig_len, digest


def safe_filename(name: str, fallback: str = "export") -> str:
    """Restrict generated filenames to safe ASCII slug characters."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._-")
    return cleaned[:120] if cleaned else fallback
