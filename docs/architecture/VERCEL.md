# Vercel deployment (JobPilot web)

The Next.js app lives in `apps/web` (monorepo).

## Required project setting

In Vercel → Project → Settings → General → **Root Directory**:

```text
apps/web
```

Leave Framework Preset as **Next.js**.

## Environment variables (Production / Preview)

| Key | Example |
|-----|---------|
| `NEXT_PUBLIC_SUPABASE_URL` | `https://xxxx.supabase.co` |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | anon key |
| `NEXT_PUBLIC_APP_URL` | `https://jobpilot-ai-rho-ashen.vercel.app` |
| `NEXT_PUBLIC_API_URL` | public FastAPI URL |

Do **not** set `SUPABASE_SERVICE_ROLE_KEY` on Vercel.

## After changing Root Directory

Redeploy the latest production deployment (Deployments → … → Redeploy).

A platform `404 NOT_FOUND` with `x-vercel-error: NOT_FOUND` usually means Root Directory is wrong or there is no successful production deployment.
