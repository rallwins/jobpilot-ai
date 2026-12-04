"""Lever public postings API adapter."""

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

LEVER_API = "https://api.lever.co/v0/postings"


class LeverAdapter:
    def __init__(
        self,
        company_slugs: list[str] | None = None,
        *,
        client: httpx.AsyncClient | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.company_slugs = company_slugs or []
        self._client = client
        self._timeout = timeout
        self.last_status: str = "ok"
        self.last_detail: str | None = None

    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(
            code="lever",
            name="Lever",
            adapter_key="lever",
            supports_official_api=True,
            requires_credentials=False,
            notes="Public postings API; configure LEVER_COMPANY_SLUGS",
        )

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]:
        slugs = list(self.company_slugs)
        extra = query.extra.get("company_slugs")
        if isinstance(extra, list):
            slugs.extend(str(s) for s in extra)
        slugs = list(dict.fromkeys(s.strip() for s in slugs if s and str(s).strip()))

        if not slugs:
            self.last_status = "misconfigured"
            self.last_detail = "No Lever company slugs configured"
            logger.warning(self.last_detail)
            return []

        results: list[RawJobPayload] = []
        owns_client = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self._timeout)
        try:
            for slug in slugs:
                url = f"{LEVER_API}/{slug}"
                try:
                    resp = await client.get(url, params={"mode": "json"})
                    if resp.status_code in (403, 404):
                        logger.warning("Lever company %s returned %s", slug, resp.status_code)
                        continue
                    resp.raise_for_status()
                    data = resp.json()
                    if not isinstance(data, list):
                        logger.warning("Unexpected Lever payload for %s", slug)
                        continue
                    fetched_at = datetime.now(timezone.utc)
                    for job in data:
                        if not isinstance(job, dict):
                            continue
                        payload = {**job, "_company_slug": slug}
                        results.append(
                            RawJobPayload(
                                source_code="lever",
                                payload=payload,
                                fetched_at=fetched_at,
                            )
                        )
                except httpx.HTTPError as exc:
                    logger.exception("Lever fetch failed for %s: %s", slug, exc)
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
        # Lever exposes createdAt as epoch milliseconds.
        created = payload.get("createdAt")
        if isinstance(created, (int, float)):
            # Heuristic: ms vs seconds
            ts = float(created)
            if ts > 1e12:
                ts = ts / 1000.0
            try:
                dt = datetime.fromtimestamp(ts, tz=timezone.utc)
                return PostingDateResult(
                    posted_at=dt,
                    verified=True,
                    source_field="createdAt",
                )
            except (OverflowError, OSError, ValueError):
                pass
        return PostingDateResult(
            posted_at=None,
            verified=False,
            source_field=None,
            notes="No verified Lever createdAt",
        )

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob:
        payload = raw.payload
        title = str(payload.get("text") or payload.get("title") or "").strip()
        company = str(
            payload.get("company")
            or payload.get("_company_slug")
            or "Unknown"
        ).strip()
        apply_url = str(
            payload.get("hostedUrl")
            or payload.get("applyUrl")
            or ""
        ).strip()
        if not apply_url:
            raise ValueError("Lever job missing hostedUrl/applyUrl")
        canonical = canonicalize_url(apply_url)

        categories = payload.get("categories") if isinstance(payload.get("categories"), dict) else {}
        location_raw = None
        if categories.get("location"):
            location_raw = str(categories["location"]).strip()
        elif payload.get("location"):
            location_raw = str(payload["location"]).strip()

        description = None
        desc = payload.get("descriptionPlain") or payload.get("description")
        if desc is not None:
            description = str(desc)

        commitment = str(categories.get("commitment") or "").lower()
        work = "remote" if "remote" in commitment or (location_raw and "remote" in location_raw.lower()) else None
        if work is None and location_raw:
            work = "onsite"
        if work is None:
            work = "unknown"

        date_result = self.extract_posting_date(raw)
        external_id = payload.get("id")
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
                "company_slug": payload.get("_company_slug"),
                "categories": categories,
                "date_source_field": date_result.source_field,
            },
        )

    def validate_job(self, job: NormalizedJob) -> ValidationResult:
        return basic_validate(job)
