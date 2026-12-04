# Repository Structure — PHASE 0

```text
j_apply/
├── apps/
│   └── web/                      # Next.js App Router (Phase 1+)
├── services/
│   ├── api/                      # FastAPI REST API
│   │   └── app/
│   │       ├── api/              # routers
│   │       ├── core/             # settings, security, logging
│   │       ├── models/           # Pydantic schemas
│   │       ├── services/         # domain services
│   │       └── adapters/         # job source adapters
│   └── worker/                   # scheduled ingest & digest entrypoints
│       └── app/
│           ├── jobs/
│           └── schedulers/
├── packages/
│   └── shared/                   # future shared TS types / contracts
├── supabase/
│   ├── migrations/               # SQL migrations (Phase 1)
│   └── seed/                     # seed profile, sources, preferences
├── docker/                       # Dockerfiles, compose overrides
├── docs/
│   ├── architecture/             # Phase 0 docs (this folder)
│   ├── runbooks/                 # operational runbooks (Phase 7)
│   └── security/                 # security checklist (Phase 7)
├── scripts/                      # local helpers
├── tests/
│   ├── unit/
│   └── integration/
├── .github/workflows/            # CI/CD (Phase 7; cron optional Phase 6)
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

Python packaging note (Phase 2): `services/api` will be installable (`pyproject.toml`); worker imports shared modules from api or a dedicated `services/common` package if circular deps appear.
