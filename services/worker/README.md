# JobPilot Worker (`services/worker`)

Scheduled discovery and email digest jobs.

Timezone: **Asia/Kolkata** (IST has no DST).

| Job | IST | Cron (UTC) |
|-----|-----|------------|
| Discovery | 08:00 / 16:00 | `30 2 * * *` / `30 10 * * *` |
| Digest | 08:15 / 16:15 | `45 2 * * *` / `45 10 * * *` |

## Phase 2 entry

Preferred trigger (HTTP):

```bash
curl -X POST http://localhost:8000/internal/discovery/run \
  -H "X-Cron-Secret: $CRON_SECRET" \
  -H "Content-Type: application/json" \
  -d '{}'
```

Local one-shot CLI (imports API services):

```bash
# Ensure services/api deps are installed and on PYTHONPATH
cd services/worker
PYTHONPATH=../api python -m app.jobs.discovery
```

Email digests and locking land in Phase 6. Not hosted as a long-running process on Vercel.
