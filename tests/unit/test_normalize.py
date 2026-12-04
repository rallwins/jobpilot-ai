"""Tests for URL canonicalization and key helpers."""

from __future__ import annotations

import pytest

from app.services.normalize import (
    canonicalize_url,
    company_key,
    location_key,
    title_key,
    urls_equivalent,
)


def test_canonicalize_strips_tracking_params():
    url = (
        "https://Example.COM/jobs/123/?utm_source=li&utm_campaign=x&gclid=abc"
        "&ref=share&id=keep#section"
    )
    assert canonicalize_url(url) == "https://example.com/jobs/123?id=keep"


def test_canonicalize_sorts_remaining_params():
    assert (
        canonicalize_url("https://jobs.example.com/a?b=2&a=1")
        == "https://jobs.example.com/a?a=1&b=2"
    )


def test_canonicalize_drops_trailing_slash_and_default_port():
    assert canonicalize_url("https://example.com:443/jobs/") == "https://example.com/jobs"
    assert canonicalize_url("http://example.com:80/") == "http://example.com/"


def test_canonicalize_rejects_empty_and_relative():
    with pytest.raises(ValueError):
        canonicalize_url("")
    with pytest.raises(ValueError):
        canonicalize_url("/relative/path")


def test_urls_equivalent_ignores_tracking():
    a = "https://boards.greenhouse.io/acme/jobs/1?utm_source=twitter"
    b = "https://boards.greenhouse.io/acme/jobs/1/"
    assert urls_equivalent(a, b)


def test_company_title_location_keys():
    assert company_key("  Acme, Inc. ") == "acme-inc"
    assert title_key("Senior AI Architect") == "senior-ai-architect"
    assert location_key("Thiruvananthapuram, India") == "thiruvananthapuram-india"
    assert location_key(None) is None
    assert location_key("   ") is None
