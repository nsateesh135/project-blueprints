# Analytics Engineering (dbt) blueprint

For: dbt projects that turn raw, already-loaded tables into tested, documented models for BI and analysis.
Examples: Northwind OLTP → star schema / OBT in BigQuery, Snowflake marts for a dashboard.
(Getting data *into* the warehouse is the data-engineering blueprint.)

## Layout it adds on top of base
```text
dbt_project.yml, packages.yml, .sqlfluff, .sqlfluffignore
profiles/profiles.yml        env-var driven dev / ci / prod targets (overlay per warehouse)
models/staging/              _sources.yml (+freshness), stg_<source>__<table>.sql, _stg_<source>.yml
models/intermediate/         int_*.sql (ephemeral)
models/marts/                fct_*/dim_*.sql, _marts.yml (tests), _exposures.yml
macros/generate_schema_name.sql   dev/CI schema isolation
data_tests/                  singular SQL tests
seeds/ snapshots/ analyses/
tests/test_smoke.py          python structure checks: naming, docs, no hard-coded tables
docs/conventions.md
.github/workflows/ci.yml     lint + slim CI (state:modified+, --defer)
.github/workflows/dbt-prod.yml   scheduled prod build, freshness, docs, manifest, failure alert
```

## Overlays (`--cloud`)
- `gcp` — BigQuery profile, sqlfluff bigquery dialect, Workload Identity in workflows (default)
- `snowflake` — Snowflake key-pair profile and dialect
- `none` — dbt-core only; add an adapter and CI credentials yourself

## Stage ladder
| Stage | You have |
|---|---|
| dev | dbt_project at root, layers, sources, env-var profiles, schema isolation, pinned dbt |
| staging | key tests, descriptions, CI dbt build (slim), sqlfluff, freshness, conventions doc |
| prod | scheduled prod run + prod target, failure alerts, exposures, published docs, contracts, incremental big models |

## Scheduling options
GitHub Actions cron (skeleton; fine for small projects) · Cloud Run Job + Cloud Scheduler (containerise `dbt build`) ·
Cloud Composer / Airflow (when dbt is one step of a bigger DAG — use Cosmos) · dbt Cloud jobs.
