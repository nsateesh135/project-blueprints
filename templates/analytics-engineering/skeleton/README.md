# {{project_name}}

> {{description}}

## Overview
**Consumers:** which dashboards / teams / apps use these models (see exposures).
**Warehouse:** BigQuery / Snowflake — project/database and datasets/schemas.
**Refresh:** e.g. daily 06:00 UTC after raw loads land.

## Lineage
```mermaid
flowchart LR
    R[(raw sources)] --> S[staging<br/>stg_*] --> I[intermediate<br/>int_*] --> M[marts<br/>fct_* / dim_*] --> B[BI / exposures]
```
Full lineage: `make docs` (dbt docs).

## Layers
| Layer | Folder | Materialisation | Rules |
|---|---|---|---|
| Staging | `models/staging/` | view | 1:1 with a source table; rename, cast, light cleaning only |
| Intermediate | `models/intermediate/` | ephemeral | joins / business logic reused by several marts |
| Marts | `models/marts/` | table / incremental | consumer-facing facts and dimensions |

Conventions: [docs/conventions.md](docs/conventions.md)

## Sources
| Source | Loaded by | Freshness SLA |
|---|---|---|
| `shop` | ingestion pipeline | warn 24h / error 48h |

## Marts
| Model | Grain | Consumers |
|---|---|---|
| `fct_orders` | one row per order | sales dashboard |
| `dim_customers` | one row per customer | sales dashboard |

## Getting started
```bash
cp .env.example .env        # set warehouse project/account + your dev dataset
make setup                  # uv sync, pre-commit, dbt deps
make build                  # dbt build into your dev schema
make docs                   # browse lineage locally
```

## Environments
| Target | Schema/dataset | Who runs it |
|---|---|---|
| dev | `dbt_<you>` | you, locally |
| ci | `dbt_ci_pr_<n>` | GitHub Actions on each PR (slim CI) |
| prod | `analytics` / per-layer schemas | `dbt-prod` workflow on schedule |

## Testing
- `make test` — python structure checks + `dbt test`
- Generic tests in `.yml` (unique, not_null, relationships, accepted_values); singular tests in `data_tests/`

## CI/CD
- PR: lint (ruff, sqlfluff) → slim `dbt build --select state:modified+ --defer`
- main / schedule: `dbt source freshness` → `dbt build` → docs → manifest saved for slim CI
- Runbook: [docs/runbook.md](docs/runbook.md)
