# Phase 2 — Complete

## Delivered

- FastAPI app (`services/api/app/main.py`) with health, manual ingest, internal discovery
- Adapter framework + Greenhouse, Lever, Ashby, remote boards, manual
- Credential-gated stubs: Indeed, LinkedIn, Naukri
- URL canonicalization, freshness classification (never invents dates)
- Supabase persistence helpers (graceful when DB unset)
- Discovery orchestration with per-source failure isolation
- Worker CLI entry for discovery
- Unit tests for normalize, freshness, manual adapter

## Run

```bash
cd services/api
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
pytest ../../tests/unit -q
```

## Internal discovery

```bash
curl -X POST http://localhost:8000/internal/run-discovery \
  -H "X-Cron-Secret: $CRON_SECRET" \
  -H "Content-Type: application/json" \
  -d '{}'
```
