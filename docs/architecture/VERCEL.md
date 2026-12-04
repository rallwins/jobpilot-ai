# Vercel deployment (JobPilot web)

Next.js lives in **`apps/web`**. This is a monorepo — Vercel must use that folder as the project root.

## Fix for `NEXT_NO_VERSION`

Error:

> No Next.js version detected… check your Root Directory setting

### Do this in Vercel

1. Open project **jobpilot-ai** (or your linked project)
2. **Settings → General → Root Directory**
3. Click **Edit**
4. Set to:

   ```text
   apps/web
   ```

5. Enable “Include source files outside of the Root Directory…” only if needed (usually off)
6. **Save**
7. **Deployments → Redeploy** the latest production deployment  
   (or push a new commit)

### Environment variables

Still set on the Vercel project (Production):

| Key | Value |
|-----|--------|
| `NEXT_PUBLIC_SUPABASE_URL` | your Supabase URL |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | anon key |
| `NEXT_PUBLIC_APP_URL` | `https://jobpilot-ai-rho-ashen.vercel.app` |
| `NEXT_PUBLIC_API_URL` | leave empty until FastAPI is hosted |

Do **not** set `SUPABASE_SERVICE_ROLE_KEY` on Vercel.

### Why

- Repo root has no `next` in `package.json`
- `apps/web/package.json` has `next`
- Root Directory must point at `apps/web` so Vercel finds Next.js
