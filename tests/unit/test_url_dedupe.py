"""URL dedupe helper tests (Level-1 canonical URL equivalence)."""

from __future__ import annotations

from app.services.normalize import canonicalize_url, urls_equivalent


def test_same_job_different_tracking_dedupes():
    variants = [
        "https://jobs.lever.co/acme/abc-123",
        "https://jobs.lever.co/acme/abc-123/",
        "https://jobs.lever.co/acme/abc-123?utm_medium=email&fbclid=xyz",
        "https://JOBS.LEVER.CO/acme/abc-123?utm_source=li",
    ]
    canonicals = {canonicalize_url(u) for u in variants}
    assert len(canonicals) == 1
    assert all(urls_equivalent(variants[0], other) for other in variants[1:])


def test_different_jobs_do_not_dedupe():
    a = "https://jobs.lever.co/acme/abc-123"
    b = "https://jobs.lever.co/acme/abc-999"
    assert not urls_equivalent(a, b)
