"""Three-level duplicate detection for JobPilot.

Level 1: Exact canonical URL
Level 2: Cross-platform (company/title/location/ATS id / description similarity)
Level 3: Application history protection
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from app.adapters.base import NormalizedJob
from app.services.normalize import company_key, location_key, title_key

_WORD = re.compile(r"[a-z0-9]+")

# Statuses that block re-recommendation unless reapply_override is set.
_HISTORY_BLOCK_STATUSES = frozenset(
    {
        "Applied",
        "Interview Scheduled",
        "Shortlisted",
        "Rejected",
        "Withdrawn",
        "Offer Received",
    }
)


@dataclass
class DedupeDecision:
    is_duplicate: bool
    level: int | None  # 1, 2, or 3
    canonical_job_id: str | None
    reason: str
    allow_recommend: bool = True
    requires_reapply_override: bool = False


def description_similarity(a: str | None, b: str | None) -> float:
    """Simple Jaccard similarity on word tokens (0..1)."""
    if not a or not b:
        return 0.0
    ta = set(_WORD.findall(a.lower()))
    tb = set(_WORD.findall(b.lower()))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def find_level1_duplicate(
    job: NormalizedJob,
    existing_by_url: dict[str, dict[str, Any]],
) -> DedupeDecision | None:
    row = existing_by_url.get(job.canonical_url)
    if row:
        return DedupeDecision(
            is_duplicate=True,
            level=1,
            canonical_job_id=str(row.get("id")),
            reason="Exact canonical URL match",
        )
    return None


def find_level2_duplicate(
    job: NormalizedJob,
    candidates: list[dict[str, Any]],
    *,
    description_threshold: float = 0.82,
) -> DedupeDecision | None:
    ck = company_key(job.company_name)
    tk = title_key(job.title)
    lk = location_key(job.location_raw)

    for row in candidates:
        # External ATS id strong signal
        if (
            job.external_ats_id
            and row.get("external_ats_id")
            and str(job.external_ats_id) == str(row["external_ats_id"])
            and row.get("company_key") == ck
        ):
            return DedupeDecision(
                is_duplicate=True,
                level=2,
                canonical_job_id=str(row.get("id")),
                reason="Matching external ATS id + company",
            )

        if row.get("company_key") != ck or row.get("title_key") != tk:
            continue

        loc_ok = True
        if lk and row.get("location_key"):
            loc_ok = row.get("location_key") == lk
        if not loc_ok:
            continue

        sim = description_similarity(job.description, row.get("description"))
        # If descriptions missing, company+title(+location) is enough
        if job.description and row.get("description") and sim < description_threshold:
            continue

        return DedupeDecision(
            is_duplicate=True,
            level=2,
            canonical_job_id=str(row.get("id")),
            reason=f"Cross-platform match (company/title/location, desc_sim={sim:.2f})",
        )
    return None


def evaluate_application_history(
    *,
    job_id: str,
    applications: list[dict[str, Any]],
) -> DedupeDecision | None:
    """Level 3: block recommending jobs already in protected application states."""
    for app in applications:
        if str(app.get("job_id")) != str(job_id):
            continue
        status = app.get("status")
        if status in _HISTORY_BLOCK_STATUSES:
            override = bool(app.get("reapply_override"))
            return DedupeDecision(
                is_duplicate=True,
                level=3,
                canonical_job_id=job_id,
                reason=f"Application history status={status}",
                allow_recommend=override,
                requires_reapply_override=not override,
            )
    return None


def resolve_canonical_job(
    job: NormalizedJob,
    *,
    existing_by_url: dict[str, dict[str, Any]],
    cross_candidates: list[dict[str, Any]],
) -> DedupeDecision:
    """Return duplicate decision or a non-duplicate placeholder."""
    hit = find_level1_duplicate(job, existing_by_url)
    if hit:
        return hit
    hit = find_level2_duplicate(job, cross_candidates)
    if hit:
        return hit
    return DedupeDecision(
        is_duplicate=False,
        level=None,
        canonical_job_id=None,
        reason="New canonical job",
    )
