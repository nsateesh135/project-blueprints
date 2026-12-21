# Modelling conventions — {{project_name}}

## Naming
| Layer | Pattern | Example |
|---|---|---|
| Staging | `stg_<source>__<table>` | `stg_shop__orders` |
| Intermediate | `int_<entity>_<verb/description>` | `int_orders_with_customers` |
| Facts | `fct_<business process>` | `fct_orders` |
| Dimensions | `dim_<entity>` | `dim_customers` |

Columns: `snake_case`; primary keys `<entity>_id`; timestamps `<event>_at`; dates `<event>_date`; booleans `is_` / `has_`.

## Layer rules
- **Staging**: one model per source table, `source()` only here. Rename, cast, light clean. No joins. View.
- **Intermediate**: reusable joins/logic. Ephemeral unless reused heavily.
- **Marts**: what consumers query. Table, or incremental when large. Contracts on public marts.
- Never `ref()` a mart from staging; never `source()` outside staging.

## Every model must have
- A `.yml` entry with a description and grain.
- `unique` + `not_null` on its primary key; `relationships` on foreign keys in marts.

## SQL style
- Lowercase keywords, CTEs at the top (`with source as (...)`), final `select * from <last_cte>` in staging.
- Explicit column lists in marts. Linted by sqlfluff (`make lint`).

## Materialisation & cost
- Incremental facts: `unique_key`, `on_schema_change='append_new_columns'`, partition by event date, cluster by common filters.
