# Security Checklist — Outline (finalize in Phase 7)

- [ ] Supabase Auth enabled; email confirmation policy set
- [ ] RLS policies on all user-owned tables; verified with negative tests
- [ ] Service role key only in API/worker secrets
- [ ] No secrets in frontend bundle or git history
- [ ] Resume bucket private; signed URL TTL short
- [ ] FastAPI JWT validation against Supabase
- [ ] `/internal/*` routes require `CRON_SECRET`
- [ ] Rate limiting on public API routes
- [ ] Pydantic validation on all inputs
- [ ] Job description treated as untrusted in LLM prompts
- [ ] Application status `Applied` requires `user_confirmed_applied`
- [ ] Audit log on application status transitions
- [ ] Dependency vulnerability scanning in CI
- [ ] HTTPS only in production
- [ ] Unsubscribe / email preference honored
