"""Posting-date freshness classification.

Never invents posting dates. Missing/unverified dates → date_unverified.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

FreshnessClass = Literal["fresh", "recent", "older", "date_unverified"]


def classify_freshness(
    posted_at: datetime | None,
    *,
    posted_at_verified: bool,
    now: datetime | None = None,
    fresh_hours: int = 24,
    recent_hours: int = 48,
) -> FreshnessClass:
    """Classify a job by verified posting age.

    - fresh: verified and age ≤ fresh_hours (default 24h)
    - recent: verified and fresh_hours < age ≤ recent_hours (default 48h)
    - older: verified and age > recent_hours
    - date_unverified: missing date or unverified date (never invent)
    """
    if not posted_at_verified or posted_at is None:
        return "date_unverified"

    current = now or datetime.now(timezone.utc)
    posted = posted_at if posted_at.tzinfo else posted_at.replace(tzinfo=timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)

    age_hours = (current - posted).total_seconds() / 3600.0
    if age_hours < 0:
        # Future dates are treated as unverified rather than inventing a correction.
        return "date_unverified"
    if age_hours <= fresh_hours:
        return "fresh"
    if age_hours <= recent_hours:
        return "recent"
    return "older"
