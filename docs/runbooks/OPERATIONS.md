# Operational Runbook — Outline (finalize in Phase 7)

## Schedules (Asia/Kolkata)

| Job | IST | UTC cron | Entrypoint |
|-----|-----|----------|------------|
| Discovery | 08:00 / 16:00 | `30 2 * * *` / `30 10 * * *` | worker discovery |
| Digest | 08:15 / 16:15 | `45 2 * * *` / `45 10 * * *` | worker digest |

## Common operations

- Manually trigger discovery (with `CRON_SECRET`)
- Inspect latest `search_runs` metrics
- Re-enable a failed job source after fixing credentials
- Rotate secrets (Supabase, Resend, LLM, cron)
- Clear stuck execution lock (`search_runs` status `running`)

## Alerts

- Consecutive discovery failures ≥ 2 → email/ops alert
- Source failure rate spike
- Digest send failures

## Cost notes

See Phase 7 cost estimate (Supabase free/pro, Vercel hobby/pro, container host, Resend, LLM tokens).
