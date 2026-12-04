# JobPilot Worker (`services/worker`)

Scheduled discovery and email digest jobs. **Implementation starts in Phase 2 (skeleton) and Phase 6 (schedules + Resend).**

Cron (UTC, IST has no DST):

| Job | Cron |
|-----|------|
| Discovery 08:00 IST | `30 2 * * *` |
| Discovery 16:00 IST | `30 10 * * *` |
| Digest 08:15 IST | `45 2 * * *` |
| Digest 16:15 IST | `45 10 * * *` |

Invoked by external scheduler with `CRON_SECRET`; not hosted as a long-running process on Vercel.
