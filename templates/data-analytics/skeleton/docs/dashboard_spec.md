# Dashboard / report spec — {{project_name}}

**Owner:** TODO (name / team)
**Audience:** who uses it and for which decision
**Tool:** Looker Studio / Looker / Power BI / Tableau / HTML report
**Refresh schedule:** TODO (e.g. daily 07:00 UTC via refresh.yml / BI scheduler)
**Link:**

## Questions it answers
1.

## KPIs (definitions in [metrics.md](metrics.md))
| KPI | Visual | Comparison | Target / threshold |
|---|---|---|---|
| | | | |

## Filters & drill-downs
-

## Layout
```text
[ KPI tiles ............................................ ]
[ trend over time ................ ][ breakdown by dim  ]
[ detail table ......................................... ]
```

## Data sources
Tables/views, refresh dependency (e.g. after dbt-prod finishes).

## Access
Who can view / edit; row-level security; PII handling.

## Acceptance checks
- [ ] Headline numbers reconciled with:
- [ ] Filters tested
- [ ] Load time acceptable
