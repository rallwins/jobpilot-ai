"""Adapter fetch tests with mocked HTTP (respx)."""

from __future__ import annotations

import httpx
import pytest
import respx

from app.adapters.base import FetchQuery
from app.adapters.greenhouse import GreenhouseAdapter
from app.adapters.indeed import IndeedAdapter
from app.adapters.linkedin import LinkedInAdapter
from app.adapters.naukri import NaukriAdapter


@pytest.mark.asyncio
@respx.mock
async def test_greenhouse_fetch_and_normalize_mocked():
    route = respx.get(
        "https://boards-api.greenhouse.io/v1/boards/acme/jobs"
    ).mock(
        return_value=httpx.Response(
            200,
            json={
                "jobs": [
                    {
                        "id": 99,
                        "title": "Platform Engineer",
                        "absolute_url": "https://boards.greenhouse.io/acme/jobs/99?utm_source=gh",
                        "updated_at": "2026-03-01T08:00:00Z",
                        "content": "Do things",
                        "location": {"name": "Remote"},
                        "company": {"name": "Acme"},
                    }
                ]
            },
        )
    )
    adapter = GreenhouseAdapter(board_tokens=["acme"])
    raws = await adapter.fetch_jobs(FetchQuery(roles=["engineer"], locations=[]))
    assert route.called
    assert len(raws) == 1
    job = adapter.normalize_job(raws[0])
    assert job.external_ats_id == "99"
    assert job.canonical_url == "https://boards.greenhouse.io/acme/jobs/99"
    assert job.posted_at_verified is True


@pytest.mark.asyncio
async def test_credential_stubs_return_empty_misconfigured():
    for adapter in (IndeedAdapter(), LinkedInAdapter(), NaukriAdapter()):
        raws = await adapter.fetch_jobs(FetchQuery(roles=[], locations=[]))
        assert raws == []
        assert adapter.last_status == "misconfigured"
