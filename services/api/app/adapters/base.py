"""Job source adapter contract.

Implementations live alongside this module. Never invent posting dates.
Never auto-submit applications.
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


@dataclass
class AdapterFetchStatus:
    """Optional status returned by credential-gated stubs."""

    status: str  # ok | misconfigured | error
    detail: str | None = None


def basic_validate(job: NormalizedJob) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []
    if not (job.title or "").strip():
        errors.append("title is required")
    if not (job.company_name or "").strip():
        errors.append("company_name is required")
    if not (job.canonical_url or "").strip():
        errors.append("canonical_url is required")
    if not (job.apply_url or "").strip():
        errors.append("apply_url is required")
    if job.posted_at is not None and not job.posted_at_verified:
        warnings.append("posted_at present but not verified; freshness will be date_unverified")
    if job.posted_at is None and job.posted_at_verified:
        errors.append("posted_at_verified=True requires posted_at")
    return ValidationResult(ok=not errors, errors=errors, warnings=warnings)


@runtime_checkable
class JobSourceAdapter(Protocol):
    def get_source_metadata(self) -> SourceMetadata: ...

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]: ...

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob: ...

    def validate_job(self, job: NormalizedJob) -> ValidationResult: ...

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult: ...
