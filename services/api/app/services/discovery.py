"""Orchestrate job discovery across registered adapters."""

from __future__ import annotations

from typing import Any

from app.adapters.base import FetchQuery, JobSourceAdapter
from app.adapters.registry import build_adapters
from app.core.logging import get_logger
from app.core.settings import Settings, get_settings
from app.models.schemas import DiscoveryResponse, SourceRunResult
from app.services.persistence import persist_normalized_job
from app.services.search_runs import (
    LOCK_KEY_DISCOVERY,
    acquire_run_lock,
    finish_run,
)

logger = get_logger(__name__)

# Sources that participate in scheduled discovery by default.
_DISCOVERY_KEYS = (
    "greenhouse",
    "lever",
    "ashby",
    "remote_boards",
    "indeed",
    "linkedin",
    "naukri",
)


async def run_discovery(
    *,
    roles: list[str] | None = None,
    locations: list[str] | None = None,
    freshness_hours: int | None = None,
    sources: list[str] | None = None,
    settings: Settings | None = None,
    adapters: dict[str, Any] | None = None,
) -> DiscoveryResponse:
    cfg = settings or get_settings()
    run = acquire_run_lock(run_type="discovery", lock_key=LOCK_KEY_DISCOVERY, settings=cfg)
    if run is None:
        logger.warning("Discovery skipped — lock already held")
        return DiscoveryResponse(
            sources_ok=0,
            sources_failed=0,
            jobs_fetched=0,
            jobs_persisted=0,
            results=[
                SourceRunResult(
                    source_code="system",
                    ok=False,
                    status="error",
                    error="Discovery already running (execution lock)",
                )
            ],
        )

    registry = adapters or build_adapters(cfg)
    keys = sources or list(_DISCOVERY_KEYS)
    query = FetchQuery(
        roles=roles or [],
        locations=locations or [],
        freshness_hours=freshness_hours or cfg.default_freshness_hours,
    )

    results: list[SourceRunResult] = []
    jobs_fetched = 0
    jobs_persisted = 0
    sources_ok = 0
    sources_failed = 0

    try:
        for key in keys:
            adapter = registry.get(key)
            if adapter is None:
                results.append(
                    SourceRunResult(
                        source_code=key,
                        ok=False,
                        status="error",
                        error=f"Unknown adapter: {key}",
                    )
                )
                sources_failed += 1
                continue

            try:
                result = await _run_one(adapter, query, cfg)
                results.append(result)
                jobs_fetched += result.jobs_fetched
                jobs_persisted += result.jobs_persisted
                if result.ok:
                    sources_ok += 1
                else:
                    sources_failed += 1
            except Exception as exc:
                logger.exception("Discovery failed for %s: %s", key, exc)
                results.append(
                    SourceRunResult(
                        source_code=_source_code(adapter, key),
                        ok=False,
                        status="error",
                        error=str(exc),
                    )
                )
                sources_failed += 1

        metrics = {
            "sources_ok": sources_ok,
            "sources_failed": sources_failed,
            "jobs_fetched": jobs_fetched,
            "jobs_persisted": jobs_persisted,
        }
        finish_run(
            run,
            status="succeeded" if sources_failed == 0 or sources_ok > 0 else "failed",
            metrics=metrics,
            settings=cfg,
        )
    except Exception as exc:
        finish_run(run, status="failed", error=str(exc), settings=cfg)
        raise

    return DiscoveryResponse(
        sources_ok=sources_ok,
        sources_failed=sources_failed,
        jobs_fetched=jobs_fetched,
        jobs_persisted=jobs_persisted,
        results=results,
    )


async def _run_one(
    adapter: JobSourceAdapter,
    query: FetchQuery,
    settings: Settings,
) -> SourceRunResult:
    meta = adapter.get_source_metadata()
    code = meta.code
    raws = await adapter.fetch_jobs(query)
    status = getattr(adapter, "last_status", "ok")
    detail = getattr(adapter, "last_detail", None)

    # Credential stubs that return empty with misconfigured are "ok" isolation-wise
    # but reported with status for operators.
    if status == "misconfigured":
        return SourceRunResult(
            source_code=code,
            ok=True,
            jobs_fetched=0,
            jobs_normalized=0,
            jobs_persisted=0,
            status="misconfigured",
            error=detail,
        )

    normalized_count = 0
    persisted_count = 0
    for raw in raws:
        try:
            job = adapter.normalize_job(raw)
            validation = adapter.validate_job(job)
            if not validation.ok:
                logger.warning(
                    "Skipping invalid job from %s: %s", code, validation.errors
                )
                continue
            normalized_count += 1
            _, persisted = persist_normalized_job(
                job,
                source_code=code,
                raw_payload=raw.payload,
                settings=settings,
            )
            if persisted:
                persisted_count += 1
        except Exception as exc:
            logger.exception("Normalize/persist failed for %s: %s", code, exc)

    ok = status != "error"
    return SourceRunResult(
        source_code=code,
        ok=ok,
        jobs_fetched=len(raws),
        jobs_normalized=normalized_count,
        jobs_persisted=persisted_count,
        status=status,
        error=detail if not ok else None,
    )


def _source_code(adapter: Any, fallback: str) -> str:
    try:
        return adapter.get_source_metadata().code
    except Exception:
        return fallback
