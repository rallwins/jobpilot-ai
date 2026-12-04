# Technical Decisions (ADRs) — PHASE 0

Decisions below are binding for Phase 1+ unless revised with approval.

---

## ADR-001: Monorepo layout

**Decision:** Single Git repository with:

- `apps/web` — Next.js App Router frontend  
- `services/api` — FastAPI application  
- `services/worker` — scheduled ingest / digest entrypoints (shared library with API where practical)  
- `supabase/` — migrations, seed, config  
- `docs/` — architecture, runbooks, security  
- `tests/` — cross-cutting integration tests  
- `.github/workflows` — CI/CD  

**Why:** Shared types/docs, atomic migrations, one PR for feature slices. Worker can import shared Python packages from `services/api` or a thin `packages/` Python path later.

---

## ADR-002: Frontend on Vercel; Python off Vercel

**Decision:** Deploy Next.js to Vercel. Deploy FastAPI + worker to a container host (Railway, Fly.io, Google Cloud Run, or AWS ECS/Fargate). Use external cron or GitHub Actions to invoke worker HTTP endpoints / CLI jobs.

**Why:** Vercel is excellent for Next.js but unsuitable for long-running Python ingest. Requirements explicitly forbid assuming a persistent Python process on Vercel.

---

## ADR-003: Supabase as system of record

**Decision:** Supabase PostgreSQL + Auth + Storage + pgvector. All user data protected by RLS. Backend uses service role only for worker/admin paths; user APIs prefer JWT + RLS-compatible access patterns.

**Why:** Matches required stack; accelerates auth, storage signed URLs, and vector search.

---

## ADR-004: No automatic application submission

**Decision:** There is no code path that posts applications to third-party ATS/apply endpoints. Status `Applied` requires an explicit authenticated user action (confirm dialog + API flag `user_confirmed=true`).

**Why:** Highest-priority business rule.

---

## ADR-005: Authorized job sources only

**Decision:** Implement adapters using official APIs, public ATS board endpoints, permitted feeds, and optional email-alert parsing. Document stubs where credentials/APIs are unavailable. Never bypass auth, bots, or paywalls.

**Why:** Legal/ToS compliance and long-term maintainability.

---

## ADR-006: Canonical jobs + source listings

**Decision:** `jobs` holds the canonical vacancy. `job_source_listings` holds per-source sightings (URL, external id, raw payload metadata) FK to `jobs`.

**Why:** Enables Level-1/2 dedupe without losing provenance.

---

## ADR-007: Configurable LLM providers

**Decision:** Abstract `LLMProvider` and `EmbeddingProvider`. Support Bedrock as optional; allow OpenAI/Anthropic/compatible endpoints via env. Tests use deterministic mocks.

**Why:** Avoid lock-in; Bedrock may not be available in all environments.

---

## ADR-008: Matching weights in user preferences

**Decision:** Default weights stored in code + seed; per-user overrides in `user_preferences.match_weights` JSONB with validation (sum = 100).

**Why:** Requirement to allow user-adjustable weights/thresholds.

---

## ADR-009: Email via Resend with notification ledger

**Decision:** Digests sent by Resend. Every send recorded in `notifications` with referenced job IDs. Dedupe key prevents re-notifying the same job unless meaningful change or reminder preference.

**Why:** Explicit anti-spam requirement.

---

## ADR-010: Shared secret for internal cron endpoints

**Decision:** Worker/API exposes `/internal/*` routes gated by `CRON_SECRET` / HMAC header. Not exposed to browser clients.

**Why:** Safe triggering from GitHub Actions / cloud scheduler without public abuse.

---

## ADR-011: Resume is authoritative for experience claims

**Decision:** Parsed resume content drives employment history in matching explanations. Profile bullets are preferences/skills hints. LLM must not invent employers, titles, or years.

**Why:** Explicit business requirement.

---

## ADR-012: Python 3.12+, Pydantic v2, async HTTP

**Decision:** FastAPI + httpx (async) + pydantic-settings. Background work via scheduled one-shot jobs (not Celery for MVP unless scale demands).

**Why:** Simpler ops for personal MVP; retries/locking inside the job runner.

---

## ADR-013: shadcn/ui + Tailwind for dashboard

**Decision:** Next.js App Router, TypeScript strict, Tailwind, shadcn/ui components. Professional SaaS aesthetic; no generic “AI purple” default theme — use a clear JobPilot brand palette defined in Phase 5 CSS variables.

**Why:** Matches stack; keeps UI maintainable.

---

## ADR-014: Migrations-first database changes

**Decision:** All schema changes via `supabase/migrations/*.sql`. No undocumented manual prod edits.

**Why:** Reproducible environments and CI checks.
