"""Manual ingest adapter tests."""

from __future__ import annotations

from app.adapters.manual import ManualAdapter


def test_manual_ignores_unverified_posted_at():
    adapter = ManualAdapter()
    raw = adapter.from_user_payload(
        {
            "url": "https://careers.example.com/jobs/1?utm_source=x",
            "title": "Architect",
            "company_name": "Example",
            "posted_at": "2026-03-01T00:00:00Z",
            "posted_at_verified": False,
        }
    )
    job = adapter.normalize_job(raw)
    assert job.canonical_url == "https://careers.example.com/jobs/1"
    assert job.posted_at is None
    assert job.posted_at_verified is False


def test_manual_accepts_verified_posted_at():
    adapter = ManualAdapter()
    raw = adapter.from_user_payload(
        {
            "url": "https://careers.example.com/jobs/2",
            "title": "Architect",
            "company_name": "Example",
            "posted_at": "2026-03-01T00:00:00+00:00",
            "posted_at_verified": True,
        }
    )
    job = adapter.normalize_job(raw)
    assert job.posted_at_verified is True
    assert job.posted_at is not None
