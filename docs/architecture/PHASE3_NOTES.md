# Phase 3 — Complete

## Delivered

- Level 1 URL dedupe (canonical URL unique + persistence path)
- Level 2 cross-platform dedupe (company/title/location/ATS id + JD similarity)
- Level 3 application history protection (`reapply_override` required to re-recommend)
- Persistence links cross-source sightings to the canonical `jobs` row
- Unit tests in `tests/unit/test_dedupe.py`

## Rules

- Never invent posting dates (unchanged; freshness module)
- Duplicates update the canonical job; new `job_source_listings` rows retain provenance
- Applied / Rejected / Withdrawn / etc. block recommendations unless override
