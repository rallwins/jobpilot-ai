"""Adapter registry — constructs configured job source adapters."""

from __future__ import annotations

from typing import Any

from app.adapters.ashby import AshbyAdapter
from app.adapters.base import JobSourceAdapter
from app.adapters.greenhouse import GreenhouseAdapter
from app.adapters.indeed import IndeedAdapter
from app.adapters.lever import LeverAdapter
from app.adapters.linkedin import LinkedInAdapter
from app.adapters.manual import ManualAdapter
from app.adapters.naukri import NaukriAdapter
from app.adapters.remote_boards import RemoteBoardsAdapter
from app.core.settings import Settings, get_settings


def build_adapters(settings: Settings | None = None) -> dict[str, Any]:
    """Return adapter_key → adapter instance for all known sources."""
    cfg = settings or get_settings()
    return {
        "greenhouse": GreenhouseAdapter(board_tokens=cfg.greenhouse_tokens),
        "lever": LeverAdapter(company_slugs=cfg.lever_slugs),
        "ashby": AshbyAdapter(board_names=cfg.ashby_boards),
        "remote_boards": RemoteBoardsAdapter(feed_urls=cfg.remote_feeds),
        "manual": ManualAdapter(),
        "indeed": IndeedAdapter(
            publisher_id=cfg.indeed_publisher_id,
            api_key=cfg.indeed_api_key,
        ),
        "linkedin": LinkedInAdapter(
            client_id=cfg.linkedin_api_client_id,
            client_secret=cfg.linkedin_api_client_secret,
        ),
        "naukri": NaukriAdapter(
            api_key=cfg.naukri_api_key,
            api_base_url=cfg.naukri_api_base_url,
        ),
    }


def get_adapter(key: str, settings: Settings | None = None) -> JobSourceAdapter:
    adapters = build_adapters(settings)
    if key not in adapters:
        raise KeyError(f"Unknown adapter key: {key}")
    return adapters[key]


def list_adapter_keys(settings: Settings | None = None) -> list[str]:
    return list(build_adapters(settings).keys())
