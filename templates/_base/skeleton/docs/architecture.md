# Architecture — {{project_name}}

## Context
What system this is part of, who uses it, upstream/downstream dependencies.

## Diagram
```mermaid
flowchart LR
    A[Source] --> B[Processing] --> C[Destination]
```

## Components
| Component | Responsibility | Tech |
|---|---|---|

## Data / request flow
1.

## Environments
| | dev | staging | prod |
|---|---|---|---|
| Runs on | local Docker | | |
| Data | sample | | |
| Deployed by | `make run` | CI | CI on merge/tag |

## Non-functional
- Scale / volume:
- Latency / freshness SLA:
- Cost estimate:
- Security (auth, PII, IAM):
