# JobPilot AI — Architecture (PHASE 0)

**Status:** Proposed — awaiting approval before Phase 1  
**Timezone:** Asia/Kolkata (IST)  
**Core rule:** Discover and rank jobs; **never** auto-submit applications.

---

## 1. System overview

JobPilot AI is a personal job-discovery and application-management platform. It ingests openings from authorized sources, deduplicates them, scores them against the candidate profile and resume, and presents ranked recommendations for **manual** review and application tracking.

```text
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Next.js    │────▶│  FastAPI API     │────▶│  Supabase       │
│  (Vercel)   │◀────│  (container)     │◀────│  Postgres+Auth  │
│  Dashboard  │     │  REST + JWT      │     │  Storage+pgvec  │
└─────────────┘     └────────┬─────────┘     └────────▲────────┘
                             │                        │
                    ┌────────▼─────────┐              │
                    │  Worker service  │──────────────┘
                    │  (scheduled)     │
                    │  ingest → match  │
                    │  → notify        │
                    └────────┬─────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
         Job adapters   LLM providers   Resend email
         (modular)      (configurable)  (digests)
```

### Components

| Component | Role | Hosting |
|-----------|------|---------|
| `apps/web` | Auth UI, dashboard, tracker, preferences | Vercel |
| `services/api` | Authenticated REST API, resume ops, match on-demand | Container (Railway / Fly / Cloud Run / ECS) |
| `services/worker` | Scheduled ingest, dedupe, scoring, digests | Same container host + external cron **or** GitHub Actions / cron |
| `supabase` | Postgres, Auth, Storage, RLS, pgvector | Supabase cloud |
| External scheduler | Trigger worker at 02:30 & 10:30 UTC | GitHub Actions / cron-job.org / cloud scheduler |

**Important:** Long-running Python processes are **not** assumed on Vercel. Ingest and digests run on the worker service (or as one-shot container jobs), not as Vercel serverless Python.

---

## 2. Request & data flows

### 2.1 User interactive flow

1. User signs in via Supabase Auth (email/password or magic link).
2. Frontend uses Supabase client for auth; calls FastAPI with the user's JWT for business APIs.
3. API validates JWT (Supabase JWKS / shared secret), enforces ownership via `user_id`.
4. User manages resumes, preferences, applications; reviews match explanations; marks status only after explicit confirmation for **Applied**.

### 2.2 Scheduled discovery flow (8:00 AM / 4:00 PM IST)

Cron (UTC): `30 2 * * *` and `30 10 * * *`

1. Acquire **execution lock** (`search_runs` row with unique active key).
2. For each enabled `job_sources` adapter: `fetch_jobs` → `normalize_job` → `validate_job` → `extract_posting_date`.
3. Persist source listings; link to canonical `jobs` via 3-level dedupe.
4. Exclude / suppress already-applied and history-protected records.
5. Hard eligibility checks → weighted AI match → store `job_matches`.
6. Update dashboard-visible data; write run metrics.
7. Release lock; alert if consecutive failures ≥ threshold.

### 2.3 Email digest flow (8:15 AM / 4:15 PM IST)

Cron (UTC): `45 2 * * *` and `45 10 * * *`

1. Select newly discovered / newly strongly matched jobs not previously notified.
2. Render top 10; send via Resend; record `notifications` with job IDs for dedupe.
3. Respect unsubscribe / preference flags.

---

## 3. Job source adapter architecture

```text
JobSourceAdapter (ABC)
├── fetch_jobs(query, since) -> list[RawJob]
├── normalize_job(raw) -> NormalizedJob
├── validate_job(job) -> ValidationResult
├── extract_posting_date(raw|job) -> PostingDateResult
└── get_source_metadata() -> SourceMeta
```

Adapters are registered in a registry. One adapter failure must not abort the run; failures are logged per source with retries for transient HTTP errors (exponential backoff, capped).

### Feasibility (authorized methods only)

| Source | MVP integration approach | Notes |
|--------|--------------------------|-------|
| Greenhouse | Public board API (`boards-api.greenhouse.io`) | Fully implementable |
| Lever | Public postings API | Fully implementable |
| Ashby | Public job board API where enabled | Fully implementable |
| Remote boards | Remotive / similar public APIs & feeds | Fully implementable where ToS allows |
| Company career pages | Curated allowlist of ATS-backed URLs | No anti-bot bypass |
| Indeed | Official partner / Publisher API **if** credentials provided | Adapter + config docs; no scraping |
| LinkedIn | Job alert email ingestion **or** official API if user has access | No login bypass / scraping |
| Naukri | Authorized API / email alerts / manual URL if available | Adapter stub + config docs if no API key |
| Manual URL | User pastes job URL / JD text | Always available in Phase 2 |

Adapters that lack authorized credentials implement the interface, return empty results with `status=misconfigured`, and document required env vars in `docs/architecture/JOB_SOURCES.md`.

---

## 4. Duplicate detection (3 levels)

```text
Level 1 — Exact URL
  canonicalize URL → strip tracking params → unique index on jobs.canonical_url

Level 2 — Cross-platform
  company_key + title_key + location_key + JD similarity / embedding
  + external ATS id (greenhouse/lever/ashby) → job_source_listings → jobs.id

Level 3 — Application history
  applications.status in (Applied, Rejected, Withdrawn, ...) blocks re-recommend
  repost detection; reapplication requires explicit manual override
```

Canonical job = one `jobs` row. Additional source sightings = `job_source_listings` rows pointing at the same `job_id`. Transactions + unique constraints prevent race inserts.

---

## 5. AI matching engine

**Hard eligibility (before scoring):** location policy, work arrangement, Indian eligibility for worldwide remote, relocation exclusion, mandatory role filters from preferences.

**Weighted score (configurable defaults):**

| Factor | Weight |
|--------|--------|
| Technical skill match | 30% |
| Architecture / leadership | 25% |
| Job responsibilities | 20% |
| Experience requirements | 10% |
| Location / work arrangement | 10% |
| Freshness | 5% |

**Providers:** pluggable (`LLMProvider` interface). Amazon Bedrock optional; OpenAI / Anthropic / local mock for tests. Job descriptions treated as **untrusted data** (prompt isolation / delimiters; never instruction).

**Embeddings:** pgvector for semantic similarity (resume ↔ JD). Scores and breakdowns stored in `job_matches`.

**Recommendation bands:** 85–100 Excellent · 70–84 Good · 50–69 Moderate · &lt;50 Low.

---

## 6. Freshness model

| Class | Rule |
|-------|------|
| Fresh | Original publication &lt; 24h |
| Recent | 24–48h |
| Older | &gt; 48h |
| Date unverified | Publication date missing |

Never invent dates. Store `posted_at` (publisher) separately from `discovered_at` (system). Primary recommendations = Fresh + Recent only (configurable).

---

## 7. Security architecture

- Supabase Auth + RLS on all user tables.
- FastAPI verifies Supabase JWT; service role only on server/worker.
- No service-role keys in frontend.
- Resumes in private Storage; signed URLs for download.
- Rate limiting on API; Pydantic validation; audit_logs for application status changes.
- Secrets via env / host secret store only.
- Prompt-injection hardening for JD text.

---

## 8. Scheduling & locking

| Event | IST | UTC cron |
|-------|-----|----------|
| Discovery | 08:00 | `30 2 * * *` |
| Discovery | 16:00 | `30 10 * * *` |
| Digest | 08:15 | `45 2 * * *` |
| Digest | 16:15 | `45 10 * * *` |

IST has no DST; UTC offsets are stable year-round.

**Execution locking:** `search_runs` unique partial index / advisory lock so overlapping cron triggers do not double-process. Processing is idempotent by canonical URL + run fingerprint.

---

## 9. Non-goals (MVP)

- Automatic application submission to ATS/employers.
- Scraping behind login walls, CAPTCHA, or paywalls.
- Guaranteeing coverage of every job board without authorized access.
- Multi-tenant SaaS billing (single-user / personal use first; schema still user-scoped).

---

## 10. Deployment topology (target)

```text
GitHub ──CI──▶ Vercel (web)
           └─▶ Container registry ──▶ API + Worker
Supabase ── Postgres / Auth / Storage
External Cron ──▶ POST /internal/discovery/run | /internal/send-digest
                  (HMAC or shared secret)
```

See `docs/architecture/TECHNICAL_DECISIONS.md` for ADRs and `docs/architecture/DATA_MODEL.md` for ER details.
