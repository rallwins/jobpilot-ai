# Implementation Plan — PHASE 0

**Rule:** Complete each phase, update README, run tests, then **stop for approval** before the next major phase.

Timezone for all schedules: **Asia/Kolkata**.

| Job | IST | UTC cron |
|-----|-----|----------|
| Discovery | 08:00 / 16:00 | `30 2 * * *` / `30 10 * * *` |
| Email digest | 08:15 / 16:15 | `45 2 * * *` / `45 10 * * *` |

---

## PHASE 0 — Architecture & foundation _(this phase)_

**Deliverables:**

- [x] Repository inspection (empty → initialized)
- [x] Architecture document
- [x] Technical ADRs
- [x] Data model + ER diagram
- [x] Job source feasibility matrix
- [x] Directory structure
- [x] `.env.example` / Docker stubs
- [x] Root README + Phase 0 gate

**Exit criteria:** You approve Phase 0.

---

## PHASE 1 — Frontend shell, Supabase, auth, schema

1. Scaffold Next.js (App Router) + TypeScript + Tailwind + shadcn/ui in `apps/web`.
2. Supabase project wiring; Auth (login/register).
3. SQL migrations for all 12 tables + RLS + indexes + constraints.
4. Profile + preferences pages (seed candidate profile from requirements).
5. Env docs; local install commands; smoke tests for auth/RLS.

**Exit:** Approve before Phase 2.

---

## PHASE 2 — FastAPI + adapter framework + persistence

1. FastAPI app skeleton, settings, JWT auth against Supabase.
2. Adapter ABC + registry; Greenhouse/Lever/Ashby + manual URL adapters.
3. Stubs for LinkedIn/Naukri/Indeed with clear misconfigured behavior.
4. Normalize/validate/persist jobs + source listings.
5. Unit tests with mocked HTTP.

**Exit:** Approve before Phase 3.

---

## PHASE 3 — Deduplication & dates & history protection

1. URL canonicalization + unique indexes.
2. Cross-source matching (company/title/location/ATS id/similarity).
3. Application-history suppression + repost handling.
4. Posting-date extraction pipeline + freshness classes.
5. Transactional merge tests / race tests.

**Exit:** Approve before Phase 4.

---

## PHASE 4 — Resumes + AI matching

1. Resume upload to Supabase Storage; signed URLs; parsing pipeline.
2. Embedding generation → pgvector.
3. Weighted scorer + hard eligibility; explanation generation with injection safeguards.
4. Configurable weights/thresholds; store `job_matches`.
5. Tests for scoring, location eligibility, prompt isolation.

**Exit:** Approve before Phase 5.

---

## PHASE 5 — Dashboard & tracker UX

1. All required pages and widgets.
2. Job cards, filters, job details, match analysis.
3. Application tracker with confirm-to-Applied gate.
4. Responsive layout; brand CSS variables.
5. Frontend tests / Playwright smoke where practical.

**Exit:** Approve before Phase 6.

---

## PHASE 6 — Email + schedules + monitoring

1. Resend client; digest templates; notification ledger dedupe.
2. Discovery + digest cron wiring (GitHub Actions and/or external scheduler).
3. Execution locking, metrics, failure alerts.
4. Preference / unsubscribe controls.
5. Timezone tests (IST fixed offset).

**Exit:** Approve before Phase 7.

---

## PHASE 7 — Hardening, CI/CD, deploy

1. Full automated test suite (unit + integration mocks).
2. GitHub Actions CI; Docker images; deploy docs (Vercel + worker host).
3. Security checklist, runbook, cost estimate.
4. Production smoke verification.

**Exit:** MVP complete.

---

## Definition of done (global)

- No auto-apply code paths.
- No fabricated posting dates or resume experience.
- Duplicates linked to canonical jobs.
- Secrets only in env.
- Migrations cover schema.
- Docs and README current per phase.
