"""Naukri adapter — authorized API or job-alert mailbox only (credential-gated stub)."""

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


class NaukriAdapter:
    def __init__(
        self,
        api_key: str | None = None,
        api_base_url: str | None = None,
    ) -> None:
        self.api_key = (api_key or "").strip()
        self.api_base_url = (api_base_url or "").strip()
        self.last_status: str = "misconfigured"
        self.last_detail: str | None = "Requires authorized API or job-alert mailbox"

    def get_source_metadata(self) -> SourceMetadata:
        return SourceMetadata(
            code="naukri",
            name="Naukri",
            adapter_key="naukri",
            supports_official_api=True,
            requires_credentials=True,
            notes="Authorized API or private job-alert email parsing only",
        )

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_base_url)

    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]:
        if not self.is_configured():
            self.last_status = "misconfigured"
            self.last_detail = "NAUKRI_API_KEY / NAUKRI_API_BASE_URL not configured"
            logger.info("Naukri adapter skipped: %s", self.last_detail)
            return []
        self.last_status = "misconfigured"
        self.last_detail = (
            "Naukri credentials present but authorized API client not yet enabled"
        )
        logger.warning(self.last_detail)
        return []

    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult:
        return PostingDateResult(posted_at=None, verified=False, notes="Naukri stub")

    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob:
        raise NotImplementedError("Naukri normalize requires authorized API payloads")

    def validate_job(self, job: NormalizedJob) -> ValidationResult:
        return basic_validate(job)
