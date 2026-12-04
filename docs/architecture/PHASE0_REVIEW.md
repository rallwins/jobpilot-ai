# PHASE 0 — Review & Approval Gate

Please review the proposed architecture and reply with approval (or requested changes) before Phase 1 begins.

---

## What was delivered

1. **Git repository** initialized on `main` (empty history; no commits yet unless you request one).
2. **Monorepo directories** for web, API, worker, Supabase, docs, Docker, tests, CI.
3. **Architecture** — components, flows, scheduling, security (`ARCHITECTURE.md`).
4. **ADRs** — hosting split, no auto-apply, authorized sources, canonical jobs (`TECHNICAL_DECISIONS.md`).
5. **Data model** — 12 tables, ER Mermaid diagram, constraints (`DATA_MODEL.md`).
6. **Job sources** — honest feasibility; Greenhouse/Lever/Ashby/remote + stubs for LinkedIn/Naukri/Indeed (`JOB_SOURCES.md`).
7. **Implementation plan** — Phases 1–7 with exit gates (`IMPLEMENTATION_PLAN.md`).
8. **`.env.example`**, **`docker-compose.yml`**, Dockerfiles, **`.gitignore`**, root **README**.

---

## Key technical proposals (confirm or revise)

| # | Proposal | Default |
|---|----------|---------|
| 1 | Monorepo: `apps/web` + `services/api` + `services/worker` | Yes |
| 2 | Next.js on Vercel; Python API/worker on container host | Yes |
| 3 | Trigger discovery/digest via external cron → secured `/internal/*` | Yes |
| 4 | Supabase Auth + RLS; service role only on server | Yes |
| 5 | Greenhouse/Lever/Ashby + manual URL in MVP; LinkedIn/Naukri/Indeed gated | Yes |
| 6 | Optional job-alert email IMAP for LinkedIn/Naukri later | Yes |
| 7 | LLM provider pluggable; Bedrock optional; `mock` for tests | Yes |
| 8 | Matching weights as in requirements (30/25/20/10/10/5) | Yes |
| 9 | Digest 15 minutes after discovery (08:15 / 16:15 IST) | Yes |
| 10 | Single primary user first; schema still user-scoped for future | Yes |

---

## Open questions for you

1. **Preferred container host** for API/worker: Railway, Fly.io, Cloud Run, ECS, or other?
2. **Supabase project**: create new, or do you already have a project URL?
3. **LLM for Phase 4**: Bedrock, OpenAI, Anthropic, or decide later (`mock` until then)?
4. **Domain / Resend**: do you have a sending domain, or use Resend onboarding domain first?
5. **Company ATS allowlist**: any must-have employers (Greenhouse/Lever board tokens) for day one?
6. **Git remote**: create GitHub repo now, or after Phase 1?

---

## Approval reply template

```text
Phase 0 approved.

Container host: <choice>
Supabase: <new | existing URL>
LLM: <bedrock | openai | anthropic | later>
Resend domain: <ready | later>
ATS boards: <list or later>
Proceed to Phase 1: yes
```

Or list specific changes you want before Phase 1.
