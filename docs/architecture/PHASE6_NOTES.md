# Phase 6 — Complete

## Delivered

- Resend digest HTML builder + send helper
- Notification dedupe key helper
- `POST /internal/send-digest` (CRON_SECRET)
- GitHub Actions schedule:
  - Discovery: `30 2 * * *` and `30 10 * * *` UTC (08:00 / 16:00 IST)
  - Digest: `45 2 * * *` and `45 10 * * *` UTC (08:15 / 16:15 IST)

## Secrets required

- `API_PUBLIC_URL`
- `CRON_SECRET`
- `RESEND_API_KEY` / `RESEND_FROM_EMAIL` / `DIGEST_TO_EMAIL` on the API host
