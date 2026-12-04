# Phase 1 — Complete

## Delivered

- Next.js App Router app in `apps/web` (TypeScript, Tailwind)
- Supabase browser/server clients + auth middleware
- Login / registration with default AI architect profile + preferences seed
- Dashboard widgets (live counts when Supabase is configured)
- Profile and search preferences editors
- SQL migrations for all 12 tables, RLS, storage bucket, audit trigger
- Route shells for jobs, applications, resumes, notifications, executions

## Install

```bash
cp apps/web/.env.local.example apps/web/.env.local
# fill NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY

# Apply migrations in Supabase SQL editor (or supabase db push)
cd apps/web && npm install && npm run dev
```

## Env

See `apps/web/.env.local.example` and root `.env.example`.
