import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "services" / "api"))

from app.adapters.base import NormalizedJob  # noqa: E402
from app.services.dedupe import (  # noqa: E402
    description_similarity,
    evaluate_application_history,
    find_level1_duplicate,
    find_level2_duplicate,
)


def _job(**kwargs) -> NormalizedJob:
    base = dict(
        title="AI Solutions Architect",
        company_name="Acme Corp",
        location_raw="Remote – India",
        work_arrangement="remote",
        description="Design GenAI RAG agentic systems on AWS with Databricks",
        apply_url="https://boards.greenhouse.io/acme/jobs/1",
        canonical_url="https://boards.greenhouse.io/acme/jobs/1",
        external_ats_id="gh-1",
    )
    base.update(kwargs)
    return NormalizedJob(**base)


def test_level1_url_match():
    job = _job()
    existing = {job.canonical_url: {"id": "job-1"}}
    hit = find_level1_duplicate(job, existing)
    assert hit and hit.level == 1 and hit.canonical_job_id == "job-1"


def test_level2_cross_platform():
    job = _job(
        canonical_url="https://jobs.lever.co/acme/abc",
        apply_url="https://jobs.lever.co/acme/abc",
        external_ats_id=None,
    )
    candidates = [
        {
            "id": "job-2",
            "company_key": "acme-corp",
            "title_key": "ai-solutions-architect",
            "location_key": "remote-india",
            "description": "Design GenAI RAG agentic systems on AWS with Databricks lakehouse",
            "external_ats_id": None,
        }
    ]
    hit = find_level2_duplicate(job, candidates)
    assert hit and hit.level == 2


def test_level3_history_blocks_without_override():
    decision = evaluate_application_history(
        job_id="job-9",
        applications=[{"job_id": "job-9", "status": "Applied", "reapply_override": False}],
    )
    assert decision and decision.level == 3
    assert decision.allow_recommend is False
    assert decision.requires_reapply_override is True


def test_description_similarity_range():
    assert description_similarity("a b c", "a b d") > 0
    assert description_similarity(None, "x") == 0
