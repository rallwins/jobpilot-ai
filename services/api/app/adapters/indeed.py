"""Indeed adapter — official publisher/partner API only (credential-gated stub)."""

from __future__ import annotations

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

logger = get_logger(__name__)


class IndeedAdapter:
    def __init__(
        self,
        publisher_id: str | None = None,
        api_key: str | None = None,
    ) -> None:
        self.publisher_id = (publisher_id or "").strip()
        self.api_key = (api_key or "").strip()
        self.last_status: str = "misconfigured"
        self.last_detail: str | None = "Requires official publisher credentials"

    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(
            code="indeed",
            name="Indeed",
            adapter_key="indeed",
            supports_official_api=True,
            requires_credentials=True,
            notes="Publisher/partner API only; no HTML scraping",
        )

    def is_configured(self) -> bool:
        return bool(self.publisher_id and self.api_key)

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]:
        if not self.is_configured():
            self.last_status = "misconfigured"
            self.last_detail = "INDEED_PUBLISHER_ID / INDEED_API_KEY not configured"
            logger.info("Indeed adapter skipped: %s", self.last_detail)
            return []
        # Official API integration reserved for when credentials + contract are available.
        self.last_status = "misconfigured"
        self.last_detail = (
            "Indeed publisher credentials present but API client not yet enabled"
        )
        logger.warning(self.last_detail)
        return []

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult:
        return PostingDateResult(posted_at=None, verified=False, notes="Indeed stub")

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob:
        raise NotImplementedError("Indeed normalize requires official API payloads")

    def validate_job(self, job: NormalizedJob) -> ValidationResult:
        return basic_validate(job)
