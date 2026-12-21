# Data Engineering blueprint

For: ETL/ELT pipelines that move data from sources (APIs, SFTP, DBs, files) into a warehouse/lake.
Examples: Spotify API → S3 → Lambda, SFTP → BigQuery, CDC → lake.

## Layout it adds on top of base
```text
src/<pkg>/            config.py, extract.py, transform.py, load.py, quality.py, pipeline.py
tests/                test_transform.py, test_quality.py, fixtures/
schemas/              JSON schemas / data contracts for outputs
dags/                 Airflow / Cloud Composer DAG (orchestration)
Dockerfile, .dockerignore, docker-compose.yml
overlays/gcp|aws →    terraform/ + .github/workflows/deploy.yml
```

## Stage ladder
| Stage | You have |
|---|---|
| dev | Dockerfile + compose, config from env, sample data, code split E/T/L |
| staging | unit tests on transforms, data-quality checks, schemas, CI, Terraform started |
| prod | orchestrator with retries, CD pipeline, Terraform remote state, alerting, runbook with backfill |

## Typical choices
- Orchestration: Cloud Composer/Airflow (many DAGs) · Cloud Scheduler + Cloud Run Job / Workflows (one or two jobs) · EventBridge + Step Functions (AWS).
- Quality: plain asserts in quality.py → pandera → Great Expectations/Soda as it grows.
- Loading: write per partition with MERGE / WRITE_TRUNCATE on the partition → idempotent re-runs.
