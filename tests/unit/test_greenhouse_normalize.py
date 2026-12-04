"""Greenhouse normalize + extract_posting_date tests (no live HTTP)."""

from __future__ import annotations

from datetime import datetime, timezone

from app.adapters.base import RawJobPayload
from app.adapters.greenhouse import GreenhouseAdapter


def _raw(payload: dict) -> RawJobPayload:
    return RawJobPayload(
        source_code="greenhouse",
        payload=payload,
        fetched_at=datetime(2026, 3, 4, tzinfo=timezone.utc),
    )


def test_normalize_greenhouse_job():
    adapter = GreenhouseAdapter(board_tokens=["acme"])
    raw = _raw(
        {
            "id": 42,
            "title": "Staff AI Architect",
            "absolute_url": "https://boards.greenhouse.io/acme/jobs/42?utm_source=x",
            "updated_at": "2026-03-03T10:00:00Z",
            "content": "<p>Build systems</p>",
            "location": {"name": "Remote - India"},
            "company": {"name": "Acme Corp"},
            "_board_token": "acme",
        }
    )
    job = adapter.normalize_job(raw)
    assert job.title == "Staff AI Architect"
    assert job.company_name == "Acme Corp"
    assert job.canonical_url == "https://boards.greenhouse.io/acme/jobs/42"
    assert job.external_ats_id == "42"
    assert job.posted_at_verified is True
    assert job.posted_at == datetime(2026, 3, 3, 10, 0, tzinfo=timezone.utc)
    assert job.work_arrangement == "remote"
    assert adapter.validate_job(job).ok


def test_extract_posting_date_missing_is_unverified():
    adapter = GreenhouseAdapter()
    result = adapter.extract_posting_date(
        _raw({"id": 1, "title": "X", "absolute_url": "https://example.com/j/1"})
    )
    assert result.posted_at is None
    assert result.verified is False


def test_normalize_without_inventing_date():
    adapter = GreenhouseAdapter()
    job = adapter.normalize_job(
        _raw(
            {
                "id": 7,
                "title": "Engineer",
                "absolute_url": "https://boards.greenhouse.io/acme/jobs/7",
                "location": {"name": "Bengaluru"},
                "_board_token": "acme",
            }
        )
    )
    assert job.posted_at is None
    assert job.posted_at_verified is False
