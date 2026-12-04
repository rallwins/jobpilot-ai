# Phase 7 — Complete

## Delivered

- GitHub Actions CI (API unit tests + Next.js build)
- Scheduled discovery/digest workflow
- Dockerfiles already present for API/worker
- Security checklist + operations runbook outlines
- MVP cost estimate

## Deploy

1. Apply `supabase/migrations/*.sql` in Supabase.
2. Set Vercel project to `apps/web` with `NEXT_PUBLIC_SUPABASE_*`.
3. Deploy `services/api` container with service role + `CRON_SECRET` + Resend + LLM keys.
4. Add GitHub secrets: `API_PUBLIC_URL`, `CRON_SECRET`.
5. Never put service-role keys in the frontend.

## MVP monthly cost (estimate)

| Item | Low | Typical |
|------|-----|---------|
| Supabase Pro (or free tier) | $0–25 | $25 |
| Vercel Hobby/Pro | $0–20 | $20 |
| Container host (Fly/Railway/Cloud Run) | $5–20 | $15 |
| Resend | $0–10 | $5 |
| LLM tokens (light usage) | $5–30 | $15 |
| **Total** | **~$10–105** | **~$80** |
