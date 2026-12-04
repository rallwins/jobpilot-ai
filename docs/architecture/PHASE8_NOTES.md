# Phase 8 — Gap closure / production readiness

Phases 0–7 delivered the MVP. Phase 8 closes remaining product gaps:

## Delivered

- Discovery **execution locking** via `search_runs` (`LOCK_KEY_DISCOVERY`)
- Pluggable **LLM + embedding** providers (`mock` default, OpenAI optional)
- Cover letter + resume suggestion APIs (`/assist/*`) — never auto-apply
- Score-and-store match persistence (`job_matches`)
- Saved jobs page
- System administration page (source status + API health)
- Assist panel on job details

## Still operator-owned

- Apply Supabase migrations in the linked project
- Configure Greenhouse/Lever/Ashby board tokens for live ingest
- Set `LLM_PROVIDER=openai` + `OPENAI_API_KEY` for non-mock generations
- GitHub Actions secrets for scheduled discovery/digest
