"""Ashby public job board API adapter."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import httpx

from app.adapters.base import (
    FetchQuery,
    NormalizedJob,
    PostingDateResult,
    RawJobPayload,
    SourceMetadata,
    ValidationResult,
    basic_validate,
)
from app.core.logging import get_logger
from app.services.normalize import canonicalize_url

logger = get_logger(__name__)

ASHBY_API = "https://api.ashbyhq.com/posting-api/job-board"


class AshbyAdapter:
    def __init__(
        self,
        board_names: list[str] | None = None,
        *,
        client: httpx.AsyncClient | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.board_names = board_names or []
        self._client = client
        self._timeout = timeout
        self.last_status: str = "ok"
        self.last_detail: str | None = None

    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(
            code="ashby",
            name="Ashby",
            adapter_key="ashby",
            supports_official_api=True,
            requires_credentials=False,
            notes="Public job board API when employer enables it; configure ASHBY_BOARD_NAMES",
        )

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]:
        boards = list(self.board_names)
        extra = query.extra.get("board_names")
        if isinstance(extra, list):
            boards.extend(str(b) for b in extra)
        boards = list(dict.fromkeys(b.strip() for b in boards if b and str(b).strip()))

        if not boards:
            self.last_status = "misconfigured"
            self.last_detail = "No Ashby board names configured"
            logger.warning(self.last_detail)
            return []

        results: list[RawJobPayload] = []
        owns_client = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self._timeout)
        try:
            for board in boards:
                url = f"{ASHBY_API}/{board}"
                try:
                    resp = await client.get(url)
                    if resp.status_code in (403, 404):
                        logger.warning(
                            "Ashby board %s returned %s — skipping", board, resp.status_code
                        )
                        continue
                    resp.raise_for_status()
                    data = resp.json()
                    jobs = data.get("jobs") if isinstance(data, dict) else None
                    if not isinstance(jobs, list):
                        logger.warning("Unexpected Ashby payload for board %s", board)
                        continue
                    fetched_at = datetime.now(timezone.utc)
                    for job in jobs:
                        if not isinstance(job, dict):
                            continue
                        payload = {**job, "_board_name": board}
                        results.append(
                            RawJobPayload(
                                source_code="ashby",
                                payload=payload,
                                fetched_at=fetched_at,
                            )
                        )
                except httpx.HTTPError as exc:
                    logger.exception("Ashby fetch failed for %s: %s", board, exc)
                    self.last_status = "error"
                    self.last_detail = str(exc)
        finally:
            if owns_client:
                await client.aclose()

        if results:
            self.last_status = "ok"
            self.last_detail = None
        return results

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult:
        payload = raw.payload
        for field in ("publishedAt", "updatedAt", "createdAt"):
            parsed = _parse_dt(payload.get(field))
            if parsed is not None:
                return PostingDateResult(
                    posted_at=parsed,
                    verified=True,
                    source_field=field,
                )
        return PostingDateResult(
            posted_at=None,
            verified=False,
            source_field=None,
            notes="No verified Ashby date field present",
        )

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob:
        payload = raw.payload
        title = str(payload.get("title") or "").strip()
        company = str(
            payload.get("department")
            or payload.get("_board_name")
            or "Unknown"
        ).strip()
        # Prefer explicit company name when present
        if isinstance(payload.get("organizationName"), str) and payload["organizationName"].strip():
            company = payload["organizationName"].strip()

        apply_url = str(
            payload.get("jobUrl")
            or payload.get("applyUrl")
            or ""
        ).strip()
        if not apply_url:
            raise ValueError("Ashby job missing jobUrl/applyUrl")
        canonical = canonicalize_url(apply_url)

        location_raw = None
        loc = payload.get("location")
        if isinstance(loc, str) and loc.strip():
            location_raw = loc.strip()
        elif isinstance(payload.get("locationName"), str):
            location_raw = payload["locationName"].strip()

        is_remote = payload.get("isRemote")
        if is_remote is True:
            work = "remote"
        elif location_raw and "remote" in location_raw.lower():
            work = "remote"
        elif location_raw:
            work = "onsite"
        else:
            work = "unknown"

        description = payload.get("descriptionHtml") or payload.get("descriptionPlain")
        if description is not None:
            description = str(description)

        date_result = self.extract_posting_date(raw)
        external_id = payload.get("id") or payload.get("jobId")
        external_ats_id = str(external_id) if external_id is not None else None

        return NormalizedJob(
            title=title,
            company_name=company,
            location_raw=location_raw,
            work_arrangement=work,
            description=description,
            apply_url=apply_url,
            canonical_url=canonical,
            external_ats_id=external_ats_id,
            posted_at=date_result.posted_at,
            posted_at_verified=date_result.verified,
            metadata={
                "board_name": payload.get("_board_name"),
                "team": payload.get("team"),
                "date_source_field": date_result.source_field,
            },
        )

    def validate_job(self, job: NormalizedJob) -> ValidationResult:
        return basic_validate(job)


def _parse_dt(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, (int, float)):
        ts = float(value)
        if ts > 1e12:
            ts = ts / 1000.0
        try:
            return datetime.fromtimestamp(ts, tz=timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
