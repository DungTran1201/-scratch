"""Application layer DTOs."""

from __future__ import annotations

from dataclasses import dataclass

from object_scraper.domain.entities import (
    JobLogEntity,
    ScrapingJobEntity,
    ScrapingJobItemEntity,
)


@dataclass(frozen=True, slots=True)
class JobSnapshotDTO:
    job: ScrapingJobEntity
    items: list[ScrapingJobItemEntity]
    logs: list[JobLogEntity]
