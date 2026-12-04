"""Execution locking and search_runs metrics."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from app.core.logging import get_logger
from app.core.settings import Settings, get_settings
from app.services.persistence import get_supabase_client

logger = get_logger(__name__)

LOCK_KEY_DISCOVERY = "discovery:global"


def acquire_run_lock(
    *,
    run_type: str,
    lock_key: str,
    user_id: str | None = None,
    settings: Settings | None = None,
) -> dict[str, Any] | None:
    """Insert a running search_runs row. Returns None if lock already held."""
    sb = get_supabase_client(settings or get_settings())
    if sb is None:
        # No DB: return ephemeral lock object so local runs still work
        return {
            "id": str(uuid4()),
            "run_type": run_type,
            "status": "running",
            "lock_key": lock_key,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "ephemeral": True,
        }

    row = {
        "user_id": user_id,
        "run_type": run_type,
        "status": "running",
        "lock_key": lock_key,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "metrics": {},
    }
    try:
        result = sb.table("search_runs").insert(row).execute()
        data = result.data or []
        return data[0] if data else row
    except Exception as exc:
        msg = str(exc).lower()
        # Unique violation / conflict → active lock held
        if "duplicate" in msg or "unique" in msg or "23505" in msg:
            logger.warning("Discovery lock already held for %s", lock_key)
            return None
        # Schema/RLS/network issues: degrade to ephemeral lock so ops can continue
        logger.warning(
            "search_runs lock insert failed (%s); using ephemeral lock", exc
        )
        return {
            "id": str(uuid4()),
            "run_type": run_type,
            "status": "running",
            "lock_key": lock_key,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "ephemeral": True,
        }


def finish_run(
    run: dict[str, Any] | None,
    *,
    status: str,
    metrics: dict[str, Any] | None = None,
    error: str | None = None,
    settings: Settings | None = None,
) -> None:
    if not run or run.get("ephemeral"):
        return
    sb = get_supabase_client(settings or get_settings())
    if sb is None or not run.get("id"):
        return
    payload = {
        "status": status,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "metrics": metrics or {},
        "error": error,
        "lock_key": None if status != "running" else run.get("lock_key"),
    }
    try:
        sb.table("search_runs").update(payload).eq("id", run["id"]).execute()
    except Exception as exc:
        logger.exception("Failed to finish search_run %s: %s", run.get("id"), exc)
