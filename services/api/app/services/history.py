"""Application history protection helpers."""

from __future__ import annotations

from typing import Any

from app.services.dedupe import evaluate_application_history


def should_recommend_job(
    *,
    job_id: str,
    applications: list[dict[str, Any]],
) -> tuple[bool, str]:
    decision = evaluate_application_history(job_id=job_id, applications=applications)
    if decision is None:
        return True, "no_blocking_history"
    if decision.allow_recommend:
        return True, "reapply_override"
    return False, decision.reason
