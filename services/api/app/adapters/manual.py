"""Manual URL / paste ingestion adapter."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.adapters.base import (
    FetchQuery,
    NormalizedJob,
    PostingDateResult,
    RawJobPayload,
    SourceMetadata,
    ValidationResult,
    basic_validate,
)
from app.services.normalize import canonicalize_url


class ManualAdapter:
    """Normalizes user-submitted job URLs. Does not scrape third-party sites."""

    def __init__(self) -> None:
        self.last_status: str = "ok"
        self.last_detail: str | None = None

    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(
            code="manual",
            name="Manual URL Ingestion",
            adapter_key="manual",
            supports_official_api=False,
            requires_credentials=False,
            notes="User-provided URL + optional pasted JD; no auto-apply",
        )

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]:
        """Manual ingestion is request-driven; discovery returns empty."""
        self.last_status = "ok"
        self.last_detail = "Manual adapter is request-driven (POST /jobs/manual)"
        return []

    def from_user_payload(self, data: dict[str, Any]) -> RawJobPayload:
        return RawJobPayload(
            source_code="manual",
            payload=dict(data),
            fetched_at=datetime.now(timezone.utc),
        )

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult:
        payload = raw.payload
        posted_at = payload.get("posted_at")
        verified = bool(payload.get("posted_at_verified"))
        if posted_at is None or not verified:
            return PostingDateResult(
                posted_at=None if not verified else _coerce_dt(posted_at),
                verified=False,
                source_field=None,
                notes="Manual dates only accepted when posted_at_verified=true",
            )
        dt = _coerce_dt(posted_at)
        if dt is None:
            return PostingDateResult(
                posted_at=None,
                verified=False,
                source_field=None,
                notes="Could not parse posted_at",
            )
        return PostingDateResult(
            posted_at=dt,
            verified=True,
            source_field="user_provided",
        )

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob:
        payload = raw.payload
        url = str(payload.get("url") or payload.get("apply_url") or "").strip()
        if not url:
            raise ValueError("Manual ingest requires url")
        canonical = canonicalize_url(url)

        title = str(payload.get("title") or "Untitled role").strip()
        company = str(payload.get("company_name") or "Unknown").strip()
        location_raw = payload.get("location_raw")
        if location_raw is not None:
            location_raw = str(location_raw).strip() or None

        description = payload.get("description")
        if description is not None:
            description = str(description)

        work = payload.get("work_arrangement")
        if work is not None:
            work = str(work)
        elif location_raw and "remote" in location_raw.lower():
            work = "remote"
        else:
            work = "unknown"

        date_result = self.extract_posting_date(raw)
        meta = dict(payload.get("metadata") or {})
        meta["ingestion"] = "manual"

        return NormalizedJob(
            title=title,
            company_name=company,
            location_raw=location_raw,
            work_arrangement=work,
            description=description,
            apply_url=url,
            canonical_url=canonical,
            external_ats_id=None,
            posted_at=date_result.posted_at if date_result.verified else None,
            posted_at_verified=date_result.verified,
            metadata=meta,
        )

    def validate_job(self, job: NormalizedJob) -> ValidationResult:
        return basic_validate(job)


def _coerce_dt(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, str) and value.strip():
        text = value.strip().replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(text)
        except ValueError:
            return None
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    return None
