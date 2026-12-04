# Job Source Integration Plan — PHASE 0

**Policy:** Authorized APIs, official feeds, job-alert emails, public career/ATS boards only. No auth bypass, anti-bot evasion, or paywall circumvention.

---

## Adapter interface (contract)

```python
class JobSourceAdapter(Protocol):
    def get_source_metadata(self) -> SourceMetadata: ...
    async def fetch_jobs(self, query: FetchQuery) -> list[RawJobPayload]: ...
    def normalize_job(self, raw: RawJobPayload) -> NormalizedJob: ...
    def validate_job(self, job: NormalizedJob) -> ValidationResult: ...
    def extract_posting_date(self, raw: RawJobPayload) -> PostingDateResult: ...
```

`PostingDateResult` must include: `posted_at: datetime | None`, `verified: bool`, `source_field: str | None`. Never invent dates.

---

## Source-by-source plan

### 1. Greenhouse (company careers) — **MVP ready**

- **Method:** Public Job Board API  
  `GET https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs?content=true`
- **Auth:** None for public boards.
- **Config:** List of board tokens in `job_sources.config` / env `GREENHOUSE_BOARD_TOKENS`.
- **Dates:** Often present in `updated_at` / `absolute_url` metadata — use only verified fields; mark unverified otherwise.
- **Status:** Full adapter in Phase 2.

### 2. Lever — **MVP ready**

- **Method:** Public postings API  
  `GET https://api.lever.co/v0/postings/{company}?mode=json`
- **Config:** `LEVER_COMPANY_SLUGS`.
- **Status:** Full adapter in Phase 2.

### 3. Ashby — **MVP ready where public**

- **Method:** Public job board API when employer enables it  
  (e.g. `https://api.ashbyhq.com/posting-api/job-board/{boardName}`)
- **Config:** `ASHBY_BOARD_NAMES`.
- **Status:** Full adapter; skip boards that return 404/403 with clear log.

### 4. Remote job boards — **MVP selective**

| Board | Approach | Notes |
|-------|----------|-------|
| Remotive | Public API | Implement if ToS/API remains public |
| Remote OK | Public JSON API | Implement if permitted |
| Others | RSS/Atom if official | Per-feed config |

Worldwide remote jobs filtered by **Indian applicant eligibility** heuristics + user override.

### 5. Indeed — **credential-gated**

- **Authorized path:** Indeed Publisher / partner API **only** with user-provided keys.
- **Without keys:** Adapter registered; `fetch_jobs` returns `[]` and `misconfigured`.
- **Not doing:** HTML scraping, captcha bypass.
- **Env:** `INDEED_PUBLISHER_ID`, `INDEED_API_KEY` (if/when available).

### 6. LinkedIn — **credential / email-gated**

- **Authorized paths:**
  1. Official LinkedIn Jobs API if the account has approved access (rare for individuals).
  2. Forwarded LinkedIn job-alert emails parsed in a private mailbox (IMAP / Resend inbound / webhook) — **opt-in**, user-owned mailbox.
- **Without access:** Adapter stub + manual URL paste.
- **Not doing:** Session cookie scraping, automation against linkedin.com login.
- **Env:** `LINKEDIN_API_*` or `JOB_ALERT_IMAP_*`.

### 7. Naukri — **credential / email-gated**

- Same pattern as LinkedIn: official API if available to user, else job-alert email parsing, else stub + manual URL.
- **Env:** `NAUKRI_API_*` or shared alert mailbox config.

### 8. Manual / paste ingestion — **always on**

- User submits job URL + optional pasted JD via dashboard.
- Normalization + dedupe + matching still apply.
- Critical for sources we cannot automate yet.

### 9. Company career allowlist

- Curated list of company domains mapped to Greenhouse/Lever/Ashby/other public ATS.
- Extensible JSON config; no generic HTML scraping of arbitrary sites in MVP.

---

## Failure isolation

- Per-source try/except in the run orchestrator.
- Transient: retry 3× with exponential backoff.
- Permanent / misconfigured: log, increment `job_sources.last_failure_at`, continue.
- Run metrics: `sources_ok`, `sources_failed`, `jobs_fetched`, `jobs_new`, `dupes_merged`.

---

## Search query defaults (from profile)

Primary role titles first, then secondary, then third priority. Location filters: Thiruvananthapuram, Remote India, Remote Worldwide (eligible). Freshness window default 48h applied after date extraction.
