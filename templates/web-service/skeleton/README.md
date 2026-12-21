# {{project_name}}

> {{description}}

## Overview
**Users / consumers:** who calls this and why.
**What it does:** main capabilities in 2–3 bullets.

## Architecture
```mermaid
flowchart LR
    U[Client] -->|HTTPS| LB[Cloud Run / ALB]
    LB --> API[API container]
    API --> DB[(Postgres)]
    API -.secrets.-> SM[Secret Manager]
```
Details: [docs/architecture.md](docs/architecture.md)

## API
Interactive docs at `/docs` (OpenAPI at `/openapi.json`) when running.

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | none | liveness |
| GET | `/ready` | none | DB reachable |
| GET/POST | `/items` | API key | example resource |

## Getting started
```bash
cp .env.example .env
make setup
make test
make run          # docker compose: postgres + migrations + api on http://localhost:8080
```

## Configuration
| Variable | Description |
|---|---|
| `DATABASE_URL` | SQLAlchemy URL, e.g. `postgresql+psycopg://app:app@db:5432/app` |
| `API_KEY` | if set, required in the `X-API-Key` header for /items |
| `LOG_LEVEL` | INFO by default |

## Database migrations
```bash
make migration m="add column x"   # autogenerate a revision
make migrate                       # apply
```

## Deployment
`main` → build image → **staging** (migrate + deploy + smoke test) → manual approval → **prod**.
Rollback and operations: [docs/runbook.md](docs/runbook.md).

## Security
Auth model, who can reach the service, PII handled, rate limits.
