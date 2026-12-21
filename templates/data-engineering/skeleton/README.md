# {{project_name}}

> {{description}}

## Overview
**Business question / consumer:** who uses this data and for what.
**Sources → destination:** e.g. `Spotify API → GCS (raw) → BigQuery (staging → marts)`
**Schedule & SLA:** e.g. daily 06:00 UTC, data available by 07:00.

## Architecture
```mermaid
flowchart LR
    S[(Source)] -->|extract| R[Raw zone<br/>GCS/S3]
    R -->|transform| T[Clean/conformed]
    T -->|load| W[(Warehouse)]
    O[Orchestrator] -.schedules.-> S
```
Details: [docs/architecture.md](docs/architecture.md)

## Data
| Dataset / table | Grain | Partition | Owner | Freshness |
|---|---|---|---|---|
| | | | | |

Schemas / contracts: [`schemas/`](schemas/)

## Getting started
```bash
cp .env.example .env
make setup
make test
make run            # runs the pipeline in Docker against sample data
```

## Configuration
| Variable | Description |
|---|---|
| `ENV` | dev / staging / prod |
| `SOURCE_URL` | where data is extracted from |
| `TARGET_TABLE` | fully-qualified destination table |

## Pipeline
| Step | Module | Notes |
|---|---|---|
| Extract | `src/{{project_slug}}/extract.py` | pagination, retries, rate limits |
| Transform | `src/{{project_slug}}/transform.py` | pure functions, unit-tested |
| Quality | `src/{{project_slug}}/quality.py` | fails the run on violations |
| Load | `src/{{project_slug}}/load.py` | idempotent (partition overwrite / MERGE) |

## Orchestration & deployment
- Orchestrator: `dags/` (Airflow/Composer) or Cloud Scheduler/EventBridge in `terraform/`
- Infra: `terraform/` · CD: `.github/workflows/deploy.yml`
- Operations, backfills, rollback: [docs/runbook.md](docs/runbook.md)

## Data quality
What is checked (nulls, uniqueness, row counts, freshness) and what happens on failure.

## Cost & security
Partitioning/clustering, service account and its roles, PII handling.
