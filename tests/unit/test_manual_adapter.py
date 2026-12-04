import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "services" / "api"))

from app.adapters.manual import ManualAdapter  # noqa: E402


def test_manual_normalize_requires_url_and_does_not_invent_dates():
    adapter = ManualAdapter()
    raw = adapter.from_user_payload(
        {
            "url": "https://careers.example.com/jobs/ai-architect?utm_source=x",
            "title": "AI Solutions Architect",
            "company_name": "Example Corp",
            "location_raw": "Remote – India",
            "description": "Build GenAI systems",
        }
    )
    job = adapter.normalize_job(raw)
    assert job.canonical_url == "https://careers.example.com/jobs/ai-architect"
    assert job.posted_at is None
    assert job.posted_at_verified is False
    assert adapter.validate_job(job).ok
