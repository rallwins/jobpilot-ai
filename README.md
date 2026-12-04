# JobPilot AI

AI-powered job discovery, matching, and application **management** platform.

**Core rule:** Find relevant new jobs, eliminate duplicates, and **never** submit an application without explicit user approval.

| Item | Value |
|------|--------|
| Timezone | Asia/Kolkata |
| Discovery | 08:00 & 16:00 IST (`30 2` / `30 10` UTC) |
| Email digest | 08:15 & 16:15 IST (`45 2` / `45 10` UTC) |
| Current phase | **Phases 0–8 complete** |
| Repo | https://github.com/rallwins/jobpilot-ai |

---

## Phase status

| Phase | Description | Status |
|-------|-------------|--------|
| 0 | Architecture, repo structure, env, plan | Done |
| 1 | Next.js, Supabase, auth, migrations, profile | Done |
| 2 | FastAPI, adapters, normalization, persistence | Done |
| 3 | Deduplication, dates, application history | Done |
| 4 | Resumes, AI matching, scoring | Done |
| 5 | Dashboard, filters, application tracker | Done |
| 6 | Resend, schedules, digests, monitoring | Done |
| 7 | Hardening, tests, CI/CD, deploy | Done |
| 8 | Gap closure: locks, LLM providers, saved/admin/assist | Done |

---

## Documentation (Phase 0)

- [Architecture](docs/architecture/ARCHITECTURE.md)
- [Technical decisions (ADRs)](docs/architecture/TECHNICAL_DECISIONS.md)
- [Data model & ER diagram](docs/architecture/DATA_MODEL.md)
- [Job sources feasibility](docs/architecture/JOB_SOURCES.md)
- [Repository structure](docs/architecture/REPO_STRUCTURE.md)
- [Implementation plan](docs/architecture/IMPLEMENTATION_PLAN.md)
- [Phase 0 review checklist](docs/architecture/PHASE0_REVIEW.md)

---

## Repository layout

```text
apps/web          Next.js dashboard (Phase 1+)
services/api      FastAPI (Phase 2+)
services/worker   Scheduled ingest & digest (Phase 2/6+)
supabase/         Migrations & seed (Phase 1+)
docs/             Architecture & ops docs
docker/           Container definitions
.github/workflows CI/CD (Phase 6/7)
```

---

## Environment

```bash
cp .env.example .env
# Fill Supabase, CRON_SECRET, and optional LLM / Resend / source credentials
```

See `.env.example` for the full variable list. **Never** put `SUPABASE_SERVICE_ROLE_KEY` in frontend code or Vercel public env.

---

## Local setup (after Phase 1+)

Installation commands will be finalized per phase. Planned:

```bash
# Frontend (Phase 1)
cd apps/web && npm install && npm run dev

# API (Phase 2)
cd services/api && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Optional Docker (backend profile)
docker compose --profile backend up --build
```

---

## Business constraints (non-negotiable)

1. **No auto-apply** — status `Applied` only after explicit user confirmation.
2. **No invented dates** — distinguish `posted_at` vs `discovered_at`.
3. **No invented experience** — resume is authoritative.
4. **Authorized sources only** — no scraping behind auth/CAPTCHA/paywalls.
5. **Deduplicate** — URL → cross-source → application history.
6. **Primary recommendations** — Fresh (≤24h) and Recent (24–48h) by default.

---

## Approval gate

Phase 0 is complete when you review `docs/architecture/PHASE0_REVIEW.md` and approve proceeding to **Phase 1**.
