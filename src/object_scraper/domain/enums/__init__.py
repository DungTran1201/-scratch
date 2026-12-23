"""Domain enumerations for Object Scraper Dashboard MVP V0.1."""

from __future__ import annotations

from enum import StrEnum


class JobStatus(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class ItemStatus(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    BLOCKED = "BLOCKED"


class ErrorType(StrEnum):
    TRANSIENT = "transient"
    PERMANENT = "permanent"
    BLOCKED = "blocked"


class BrowserStatus(StrEnum):
    CONNECTED = "Connected"
    DISCONNECTED = "Disconnected"
    ERROR = "Error"
    LOCKED = "Locked"
    CHROME_NOT_FOUND = "ChromeNotFound"


class ProfileLockState(StrEnum):
    AVAILABLE = "AVAILABLE"
    OWNED_BY_APPLICATION = "OWNED_BY_APPLICATION"
    LOCKED_BY_EXTERNAL_PROCESS = "LOCKED_BY_EXTERNAL_PROCESS"
    UNKNOWN = "UNKNOWN"


class ScrapingQualityStatus(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    EMPTY = "empty"
    FAILED = "failed"


class SyncStatus(StrEnum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    NOT_CONFIGURED = "NOT_CONFIGURED"
