# Operational Runbook

## Schedules (Asia/Kolkata, no DST)

| Job | IST | UTC cron |
|-----|-----|----------|
| Discovery | 08:00 / 16:00 | `30 2 * * *` / `30 10 * * *` |
| Digest | 08:15 / 16:15 | `45 2 * * *` / `45 10 * * *` |

## Manual triggers

```bash
curl -X POST "$API_PUBLIC_URL/internal/discovery/run" \
  -H "X-Cron-Secret: $CRON_SECRET" -H "Content-Type: application/json" -d '{}'

curl -X POST "$API_PUBLIC_URL/internal/send-digest" \
  -H "X-Cron-Secret: $CRON_SECRET" -H "Content-Type: application/json" \
  -d '{"slot":"manual","jobs":[],"newly_discovered":0,"strong_matches":0}'
```

## Stuck locks

Inspect `search_runs` where `status='running'`. Mark failed if the worker died mid-run.

## Source failures

Check `job_sources.last_error`. Misconfigured LinkedIn/Naukri/Indeed adapters are expected until credentials exist.

## Incidents

- Repeated discovery failures: verify container health + Supabase connectivity.
- Digest duplicates: ensure `notifications.dedupe_key` unique constraint is applied.
- Accidental Applied status: DB check constraint requires `user_confirmed_applied=true`.
