"""LinkedIn adapter — official API or job-alert mailbox only (credential-gated stub)."""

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


class LinkedInAdapter:
    def __init__(
        self,
        client_id: str | None = None,
        client_secret: str | None = None,
    ) -> None:
        self.client_id = (client_id or "").strip()
        self.client_secret = (client_secret or "").strip()
        self.last_status: str = "misconfigured"
        self.last_detail: str | None = "Requires official API or job-alert mailbox"

    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(
            code="linkedin",
            name="LinkedIn",
            adapter_key="linkedin",
            supports_official_api=True,
            requires_credentials=True,
            notes="Official Jobs API or private job-alert email parsing only; no session scraping",
        )

    def is_configured(self) -> bool:
        return bool(self.client_id and self.client_secret)

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]:
        if not self.is_configured():
            self.last_status = "misconfigured"
            self.last_detail = (
                "LINKEDIN_API_CLIENT_ID / LINKEDIN_API_CLIENT_SECRET not configured"
            )
            logger.info("LinkedIn adapter skipped: %s", self.last_detail)
            return []
        self.last_status = "misconfigured"
        self.last_detail = (
            "LinkedIn credentials present but authorized Jobs API client not yet enabled"
        )
        logger.warning(self.last_detail)
        return []

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult:
        return PostingDateResult(posted_at=None, verified=False, notes="LinkedIn stub")

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob:
        raise NotImplementedError("LinkedIn normalize requires authorized API payloads")

    def validate_job(self, job: NormalizedJob) -> ValidationResult:
        return basic_validate(job)
