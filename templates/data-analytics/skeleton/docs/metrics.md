# Metric definitions — {{project_name}}

Single source of truth. Code: `src/{{project_slug}}/metrics.py` (tested).

| Metric | Definition | Formula | Grain | Filters | Owner |
|---|---|---|---|---|---|
| Conversion rate | Share of users who purchased | `conversions / users` (0 when no users) | day × channel | excludes internal traffic | |
| % change | Relative change vs comparison period | `(new - old) / old`, undefined when old = 0 | any | — | |
