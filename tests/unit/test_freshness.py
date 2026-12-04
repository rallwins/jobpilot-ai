"""Tests for freshness classification — never invent dates."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.services.freshness import classify_freshness


NOW = datetime(2026, 3, 4, 12, 0, tzinfo=timezone.utc)


def test_unverified_when_missing_date():
    assert (
        classify_freshness(None, posted_at_verified=False, now=NOW)
        == "date_unverified"
    )


def test_unverified_when_date_present_but_not_verified():
    posted = NOW - timedelta(hours=2)
    assert (
        classify_freshness(posted, posted_at_verified=False, now=NOW)
        == "date_unverified"
    )


def test_unverified_when_verified_flag_without_date():
    assert (
        classify_freshness(None, posted_at_verified=True, now=NOW)
        == "date_unverified"
    )


def test_fresh_recent_older():
    assert (
        classify_freshness(NOW - timedelta(hours=6), posted_at_verified=True, now=NOW)
        == "fresh"
    )
    assert (
        classify_freshness(NOW - timedelta(hours=36), posted_at_verified=True, now=NOW)
        == "recent"
    )
    assert (
        classify_freshness(NOW - timedelta(hours=72), posted_at_verified=True, now=NOW)
        == "older"
    )


def test_future_date_is_unverified_not_invented():
    future = NOW + timedelta(hours=5)
    assert (
        classify_freshness(future, posted_at_verified=True, now=NOW)
        == "date_unverified"
    )


def test_naive_datetime_assumed_utc():
    naive = (NOW - timedelta(hours=1)).replace(tzinfo=None)
    assert classify_freshness(naive, posted_at_verified=True, now=NOW) == "fresh"
