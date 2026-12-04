# Data Model & ER Diagram — PHASE 0

All tables use UUID primary keys, `created_at` / `updated_at` timestamptz, and RLS where user-owned.

---

## ER diagram

```mermaid
erDiagram
  profiles ||--o{ resumes : owns
  profiles ||--o{ candidate_skills : has
  profiles ||--o| user_preferences : configures
  profiles ||--o{ applications : tracks
  profiles ||--o{ notifications : receives
  profiles ||--o{ audit_logs : generates
  profiles ||--o{ search_runs : owns

  job_sources ||--o{ job_source_listings : provides
  jobs ||--o{ job_source_listings : seen_as
  jobs ||--o{ job_matches : scored_as
  jobs ||--o{ applications : applied_via
  resumes ||--o{ job_matches : matched_with
  profiles ||--o{ job_matches : for_user
  search_runs ||--o{ notifications : may_trigger

  profiles {
    uuid id PK
    text full_name
    text email
    text headline
    jsonb summary_bullets
    text preferred_timezone
    timestamptz created_at
    timestamptz updated_at
  }

  resumes {
    uuid id PK
    uuid user_id FK
    text title
    text storage_path
    text mime_type
    boolean is_primary
    jsonb parsed_content
    timestamptz created_at
    timestamptz updated_at
  }

  candidate_skills {
    uuid id PK
    uuid user_id FK
    text skill_name
    text category
    int proficiency
    boolean source_from_resume
  }

  user_preferences {
    uuid id PK
    uuid user_id FK
    jsonb target_roles
    jsonb locations
    jsonb work_arrangements
    jsonb match_weights
    numeric min_match_score
    int freshness_hours
    boolean email_digest_enabled
    text digest_email
    boolean exclude_relocation
    jsonb source_toggles
  }

  job_sources {
    uuid id PK
    text code UK
    text name
    text adapter_key
    boolean enabled
    jsonb config
    timestamptz last_success_at
    timestamptz last_failure_at
    text last_error
  }

  jobs {
    uuid id PK
    text canonical_url UK
    text title
    text company_name
    text company_key
    text title_key
    text location_raw
    text location_key
    text work_arrangement
    text description
    timestamptz posted_at
    text freshness_class
    boolean posted_at_verified
    timestamptz discovered_at
    text primary_source_code
    text external_ats_id
    vector embedding
    jsonb metadata
  }

  job_source_listings {
    uuid id PK
    uuid job_id FK
    uuid source_id FK
    text source_job_url
    text external_job_id
    jsonb raw_payload
    timestamptz first_seen_at
    timestamptz last_seen_at
  }

  job_matches {
    uuid id PK
    uuid user_id FK
    uuid job_id FK
    uuid resume_id FK
    numeric match_score
    jsonb scoring_breakdown
    jsonb matched_skills
    jsonb missing_skills
    text experience_match
    text location_match
    text seniority_match
    text recommendation
    text explanation
    jsonb risk_factors
    text model_provider
    timestamptz scored_at
  }

  applications {
    uuid id PK
    uuid user_id FK
    uuid job_id FK
    text status
    timestamptz applied_at
    boolean user_confirmed_applied
    text recruiter_name
    text recruiter_email
    text notes
    jsonb interview_notes
    boolean reapply_override
    timestamptz status_changed_at
  }

  search_runs {
    uuid id PK
    uuid user_id FK
    text run_type
    text status
    text lock_key
    timestamptz started_at
    timestamptz finished_at
    jsonb metrics
    text error
  }

  notifications {
    uuid id PK
    uuid user_id FK
    uuid search_run_id FK
    text channel
    text template
    jsonb payload
    jsonb job_ids
    text dedupe_key UK
    timestamptz sent_at
    text provider_message_id
    text status
  }

  audit_logs {
    uuid id PK
    uuid user_id FK
    text entity_type
    uuid entity_id
    text action
    jsonb before
    jsonb after
    text ip
    timestamptz created_at
  }
```

---

## Relationship summary

| From | To | Cardinality | Purpose |
|------|-----|-------------|---------|
| profiles | resumes | 1:N | Multiple resume versions |
| profiles | candidate_skills | 1:N | Skills inventory |
| profiles | user_preferences | 1:1 | Search / match / email prefs |
| job_sources | job_source_listings | 1:N | Ingestion provenance |
| jobs | job_source_listings | 1:N | Same job on many boards |
| jobs | job_matches | 1:N | Per-user scores |
| resumes | job_matches | 1:N | Which resume was used |
| jobs | applications | 1:N | Tracker (usually 1 active per user+job) |
| search_runs | notifications | 1:N | Digest tied to run |
| profiles | audit_logs | 1:N | Status / preference changes |

---

## Critical constraints (to implement in migrations)

- `jobs.canonical_url` UNIQUE (Level 1).
- `job_source_listings (source_id, external_job_id)` UNIQUE WHERE external_job_id IS NOT NULL.
- `job_source_listings (source_id, source_job_url)` UNIQUE after URL normalize.
- `job_matches (user_id, job_id, resume_id)` UNIQUE.
- `applications (user_id, job_id)` UNIQUE for active protection (or unique where status not withdrawn — finalized in Phase 1 migration).
- `notifications.dedupe_key` UNIQUE.
- `search_runs.lock_key` UNIQUE WHERE status = 'running'.
- Check constraint: `applications.status = 'Applied'` implies `user_confirmed_applied = true`.
- Indexes: `jobs.posted_at`, `jobs.discovered_at`, `jobs.freshness_class`, `jobs.company_key`, `job_matches.match_score`, `applications.status`.

---

## Application status enum

`Discovered` → `Recommended` → `Interested` → `Resume Prepared` → `Ready for Review` → `Applied` → `Interview Scheduled` → `Shortlisted` → `Offer Received`  
Terminal / side: `Rejected`, `Withdrawn`.

Transitions audited via `audit_logs`.
