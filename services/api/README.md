# JobPilot API (`services/api`)

FastAPI backend for job discovery adapters, normalization, and persistence.

**Rules:** never auto-submit applications; never invent posting dates; authorized APIs only.

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (recommended)

## Install

```bash
cd services/api
~/.local/bin/uv venv .venv --python 3.12
source .venv/bin/activate
~/.local/bin/uv pip install -r requirements.txt
# or: ~/.local/bin/uv sync --all-extras
```

Copy env from the monorepo root:

```bash
cp ../../.env.example ../../.env
# set SUPABASE_*, CRON_SECRET, GREENHOUSE_BOARD_TOKENS, LEVER_COMPANY_SLUGS, ASHBY_BOARD_NAMES as needed
```

## Run

```bash
cd services/api
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Health: `GET http://localhost:8000/health`

## Key endpoints

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/health` | none | Liveness + config flags |
| GET | `/jobs` | Bearer JWT | List persisted jobs |
| POST | `/jobs/manual` | Bearer JWT | Manual URL ingestion |
| POST | `/internal/discovery/run` | `X-Cron-Secret` | Run adapter discovery |

## Adapters

| Key | Status |
|-----|--------|
| `greenhouse` | Public Job Board API |
| `lever` | Public postings API |
| `ashby` | Public job board API |
| `remote_boards` | Remotive / configured JSON feeds |
| `manual` | User URL paste |
| `indeed` / `linkedin` / `naukri` | Stubs → empty + `misconfigured` without credentials |

## Tests

From `services/api` (pytest path configured in `pyproject.toml`):

```bash
source .venv/bin/activate
pytest ../../tests/unit -q
```

Or:

```bash
cd services/api && uv run pytest ../../tests/unit -q
```
