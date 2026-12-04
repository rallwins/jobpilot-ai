"""CLI entrypoint for scheduled discovery."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Allow importing the API package
API_ROOT = Path(__file__).resolve().parents[3] / "api"
sys.path.insert(0, str(API_ROOT))

from app.services.discovery import run_discovery  # noqa: E402


async def main() -> None:
    result = await run_discovery()
    print(
        f"discovery complete ok={result.sources_ok} failed={result.sources_failed} "
        f"fetched={result.jobs_fetched} persisted={result.jobs_persisted}"
    )


if __name__ == "__main__":
    asyncio.run(main())
