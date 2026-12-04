"""Job source adapter contract (PHASE 0).

Implementations land in Phase 2. This module defines the shared interface only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class SourceMetadata:
    code: str
    name: str
    adapter_key: str
    supports_official_api: bool
    requires_credentials: bool
    notes: str = ""


@dataclass
class FetchQuery:
    roles: list[str]
    locations: list[str]
    since: datetime | None = None
    freshness_hours: int = 48
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class RawJobPayload:
    source_code: str
    payload: dict[str, Any]
    fetched_at: datetime


@dataclass
class PostingDateResult:
    posted_at: datetime | None
    verified: bool
    source_field: str | None = None
    notes: str | None = None


@dataclass
class NormalizedJob:
    title: str
    company_name: str
    location_raw: str | None
    work_arrangement: str | None
    description: str | None
    apply_url: str
    canonical_url: str
    external_ats_id: str | None = None
    posted_at: datetime | None = None
    posted_at_verified: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@runtime_checkable
class JobSourceAdapter(Protocol):
    def get_source_metadata(self) -> SourceMetadata: ...

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]: ...

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob: ...

    def validate_job(self, job: NormalizedJob) -> ValidationResult: ...

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult: ...
