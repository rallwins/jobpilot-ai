"""Greenhouse public Job Board API adapter."""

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

GREENHOUSE_API = "https://boards-api.greenhouse.io/v1/boards"


class GreenhouseAdapter:
    def __init__(
        self,
        board_tokens: list[str] | None = None,
        *,
        client: httpx.AsyncClient | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.board_tokens = board_tokens or []
        self._client = client
        self._timeout = timeout
        self.last_status: str = "ok"
        self.last_detail: str | None = None

    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(
            code="greenhouse",
            name="Greenhouse",
            adapter_key="greenhouse",
            supports_official_api=True,
            requires_credentials=False,
            notes="Public Job Board API; configure GREENHOUSE_BOARD_TOKENS",
        )

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]:
        tokens = list(self.board_tokens)
        extra_tokens = query.extra.get("board_tokens")
        if isinstance(extra_tokens, list):
            tokens.extend(str(t) for t in extra_tokens)
        tokens = list(dict.fromkeys(t.strip() for t in tokens if t and str(t).strip()))

        if not tokens:
            self.last_status = "misconfigured"
            self.last_detail = "No Greenhouse board tokens configured"
            logger.warning(self.last_detail)
            return []

        results: list[RawJobPayload] = []
        owns_client = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self._timeout)
        try:
            for token in tokens:
                url = f"{GREENHOUSE_API}/{token}/jobs"
                try:
                    resp = await client.get(url, params={"content": "true"})
                    if resp.status_code in (403, 404):
                        logger.warning(
                            "Greenhouse board %s returned %s", token, resp.status_code
                        )
                        continue
                    resp.raise_for_status()
                    data = resp.json()
                    jobs = data.get("jobs") if isinstance(data, dict) else None
                    if not isinstance(jobs, list):
                        logger.warning("Unexpected Greenhouse payload for board %s", token)
                        continue
                    fetched_at = datetime.now(timezone.utc)
                    for job in jobs:
                        if not isinstance(job, dict):
                            continue
                        payload = {**job, "_board_token": token}
                        results.append(
                            RawJobPayload(
                                source_code="greenhouse",
                                payload=payload,
                                fetched_at=fetched_at,
                            )
                        )
                except httpx.HTTPError as exc:
                    logger.exception("Greenhouse fetch failed for board %s: %s", token, exc)
                    self.last_status = "error"
                    self.last_detail = str(exc)
        finally:
            if owns_client:
                await client.aclose()

        if results:
            self.last_status = "ok"
            self.last_detail = None
        elif self.last_status == "ok":
            self.last_status = "ok"
            self.last_detail = "No jobs returned"
        return results

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult:
        payload = raw.payload
        # Greenhouse commonly exposes updated_at; treat as verified when present.
        for field in ("updated_at", "created_at", "first_published"):
            value = payload.get(field)
            parsed = _parse_dt(value)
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
            notes="No verified Greenhouse date field present",
        )

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob:
        payload = raw.payload
        title = str(payload.get("title") or "").strip()
        company = _company_name(payload)
        apply_url = str(payload.get("absolute_url") or "").strip()
        if not apply_url:
            raise ValueError("Greenhouse job missing absolute_url")
        canonical = canonicalize_url(apply_url)

        location_raw = _location(payload)
        description = payload.get("content")
        if description is not None:
            description = str(description)

        date_result = self.extract_posting_date(raw)
        external_id = payload.get("id")
        external_ats_id = str(external_id) if external_id is not None else None

        work = _infer_work_arrangement(location_raw, title)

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
                "board_token": payload.get("_board_token"),
                "departments": payload.get("departments"),
                "offices": payload.get("offices"),
                "date_source_field": date_result.source_field,
            },
        )

    def validate_job(self, job: NormalizedJob) -> ValidationResult:
        return basic_validate(job)


def _company_name(payload: dict[str, Any]) -> str:
    company = payload.get("company")
    if isinstance(company, dict) and company.get("name"):
        return str(company["name"]).strip()
    if isinstance(company, str) and company.strip():
        return company.strip()
    # Fall back to board token as last resort label (not invented employer)
    token = payload.get("_board_token")
    if token:
        return str(token).strip()
    return "Unknown"


def _location(payload: dict[str, Any]) -> str | None:
    loc = payload.get("location")
    if isinstance(loc, dict):
        name = loc.get("name")
        return str(name).strip() if name else None
    if isinstance(loc, str) and loc.strip():
        return loc.strip()
    offices = payload.get("offices")
    if isinstance(offices, list) and offices:
        names = []
        for office in offices:
            if isinstance(office, dict) and office.get("name"):
                names.append(str(office["name"]).strip())
        if names:
            return ", ".join(names)
    return None


def _infer_work_arrangement(location: str | None, title: str) -> str | None:
    text = f"{location or ''} {title}".lower()
    if "remote" in text:
        return "remote"
    if "hybrid" in text:
        return "hybrid"
    if location:
        return "onsite"
    return "unknown"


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
