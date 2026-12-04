"""Remote job board adapter (Remotive public API + optional feed URLs)."""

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

REMOTIVE_API = "https://remotive.com/api/remote-jobs"


class RemoteBoardsAdapter:
    """Fetches public remote board APIs when configured.

    Without REMOTE_BOARD_FEEDS (or remotive default when feeds empty but
    explicitly enabled via extra), returns empty with misconfigured status.
    """

    def __init__(
        self,
        feed_urls: list[str] | None = None,
        *,
        client: httpx.AsyncClient | None = None,
        timeout: float = 30.0,
        include_remotive_by_default: bool = False,
    ) -> None:
        self.feed_urls = feed_urls or []
        self._client = client
        self._timeout = timeout
        self.include_remotive_by_default = include_remotive_by_default
        self.last_status: str = "ok"
        self.last_detail: str | None = None

    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(
            code="remote_boards",
            name="Remote Job Boards",
            adapter_key="remote_boards",
            supports_official_api=True,
            requires_credentials=False,
            notes="Public Remotive API / configured feed URLs only",
        )

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]:
        feeds = list(self.feed_urls)
        extra = query.extra.get("feed_urls")
        if isinstance(extra, list):
            feeds.extend(str(u) for u in extra)
        feeds = list(dict.fromkeys(u.strip() for u in feeds if u and str(u).strip()))

        use_remotive = self.include_remotive_by_default or any(
            "remotive" in f.lower() for f in feeds
        ) or query.extra.get("use_remotive") is True

        if not feeds and not use_remotive:
            self.last_status = "misconfigured"
            self.last_detail = "No remote board feeds configured"
            logger.warning(self.last_detail)
            return []

        results: list[RawJobPayload] = []
        owns_client = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self._timeout)
        try:
            if use_remotive or not feeds:
                results.extend(await self._fetch_remotive(client, query))
            for feed in feeds:
                if "remotive" in feed.lower():
                    continue
                # Only attempt JSON-looking feed URLs; skip opaque RSS for Phase 2.
                if feed.endswith(".json") or "api" in feed.lower():
                    try:
                        resp = await client.get(feed)
                        if resp.status_code in (403, 404):
                            logger.warning("Remote feed %s returned %s", feed, resp.status_code)
                            continue
                        resp.raise_for_status()
                        data = resp.json()
                        jobs = _extract_job_list(data)
                        fetched_at = datetime.now(timezone.utc)
                        for job in jobs:
                            payload = {**job, "_feed_url": feed}
                            results.append(
                                RawJobPayload(
                                    source_code="remote_boards",
                                    payload=payload,
                                    fetched_at=fetched_at,
                                )
                            )
                    except (httpx.HTTPError, ValueError) as exc:
                        logger.exception("Remote feed fetch failed for %s: %s", feed, exc)
                        self.last_status = "error"
                        self.last_detail = str(exc)
                else:
                    logger.info("Skipping non-JSON remote feed in Phase 2: %s", feed)
        finally:
            if owns_client:
                await client.aclose()

        if results:
            self.last_status = "ok"
            self.last_detail = None
        return results

    async def _fetch_remotive(
        self, client: httpx.AsyncClient, query: FetchQuery
    ) -> list[RawJobPayload]:
        params: dict[str, str] = {}
        if query.roles:
            params["search"] = query.roles[0]
        try:
            resp = await client.get(REMOTIVE_API, params=params or None)
            resp.raise_for_status()
            data = resp.json()
            jobs = data.get("jobs") if isinstance(data, dict) else None
            if not isinstance(jobs, list):
                return []
            fetched_at = datetime.now(timezone.utc)
            out: list[RawJobPayload] = []
            for job in jobs:
                if not isinstance(job, dict):
                    continue
                payload = {**job, "_feed_url": REMOTIVE_API}
                out.append(
                    RawJobPayload(
                        source_code="remote_boards",
                        payload=payload,
                        fetched_at=fetched_at,
                    )
                )
            return out
        except httpx.HTTPError as exc:
            logger.exception("Remotive fetch failed: %s", exc)
            self.last_status = "error"
            self.last_detail = str(exc)
            return []

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult:
        payload = raw.payload
        for field in ("publication_date", "published_at", "date", "created_at"):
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
            notes="No verified remote-board date field",
        )

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob:
        payload = raw.payload
        title = str(payload.get("title") or "").strip()
        company = str(
            payload.get("company_name")
            or payload.get("company")
            or "Unknown"
        ).strip()
        apply_url = str(payload.get("url") or payload.get("job_url") or "").strip()
        if not apply_url:
            raise ValueError("Remote board job missing url")
        canonical = canonicalize_url(apply_url)

        location_raw = payload.get("candidate_required_location") or payload.get("location")
        if location_raw is not None:
            location_raw = str(location_raw).strip() or None

        description = payload.get("description")
        if description is not None:
            description = str(description)

        date_result = self.extract_posting_date(raw)
        external_id = payload.get("id")
        external_ats_id = str(external_id) if external_id is not None else None

        return NormalizedJob(
            title=title,
            company_name=company,
            location_raw=location_raw,
            work_arrangement="remote",
            description=description,
            apply_url=apply_url,
            canonical_url=canonical,
            external_ats_id=external_ats_id,
            posted_at=date_result.posted_at,
            posted_at_verified=date_result.verified,
            metadata={
                "feed_url": payload.get("_feed_url"),
                "date_source_field": date_result.source_field,
            },
        )

    def validate_job(self, job: NormalizedJob) -> ValidationResult:
        return basic_validate(job)


def _extract_job_list(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [j for j in data if isinstance(j, dict)]
    if isinstance(data, dict):
        for key in ("jobs", "results", "items"):
            val = data.get(key)
            if isinstance(val, list):
                return [j for j in val if isinstance(j, dict)]
    return []


def _parse_dt(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
