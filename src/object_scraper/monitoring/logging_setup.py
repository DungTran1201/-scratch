"""Structured logging with automatic secret redaction."""

from __future__ import annotations

import logging
from pathlib import Path

from object_scraper.common.sanitizers import redact_secrets


class SecretRedactionFilter(logging.Filter):
    """Sanitize sensitive tokens, headers, and keys before emitting log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            rendered = record.getMessage()
        except Exception:  # pragma: no cover - defensive formatter safety
            rendered = str(record.msg)
        redacted = redact_secrets(rendered)
        if redacted != rendered:
            record.msg = redacted
            record.args = ()
        return True


def configure_logging(log_dir: Path, level: str = "INFO") -> logging.Logger:
    """Configure root package logger with UTF-8 file handler and redaction filter."""
    log_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("object_scraper")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.propagate = False

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)sZ | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )
    redaction_filter = SecretRedactionFilter()

    file_handler = logging.FileHandler(log_dir / "object_scraper.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.addFilter(redaction_filter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    stream_handler.addFilter(redaction_filter)
    logger.addHandler(stream_handler)

    return logger
