# Phase 4 — Complete

## Delivered

- Weighted matching engine with hard location eligibility
- Default weights 30/25/20/10/10/5
- Title-only matches cannot force Excellent/Apply
- JD treated as untrusted data (`sanitize_jd_for_llm`)
- Resume text parser (no fabricated experience)
- `POST /matching/score` authenticated API
- Unit tests for scoring, relocation hard-fail, prompt isolation

## Next

Embeddings + Bedrock/OpenAI provider adapters can plug into the same `MatchResult` shape without changing the API contract.
