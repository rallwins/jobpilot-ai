import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "services" / "api"))

from app.services.email_digest import build_digest_html, digest_dedupe_key  # noqa: E402


def test_digest_dedupe_stable():
    a = digest_dedupe_key("u1", ["b", "a"], "morning")
    b = digest_dedupe_key("u1", ["a", "b"], "morning")
    assert a == b
    assert digest_dedupe_key("u1", ["a"], "evening") != a


def test_digest_html_contains_dashboard_and_top_jobs():
    html = build_digest_html(
        jobs=[
            {
                "company_name": "Acme",
                "title": "AI Architect",
                "location_raw": "Remote – India",
                "match_score": 91,
                "posted_at": "2026-03-04",
                "explanation": "Strong GenAI overlap",
                "canonical_url": "https://example.com/j/1",
            }
        ],
        dashboard_url="https://app.example/dashboard",
        newly_discovered=3,
        strong_matches=1,
    )
    assert "AI Architect" in html
    assert "https://app.example/dashboard" in html
    assert "never auto-applies" in html
