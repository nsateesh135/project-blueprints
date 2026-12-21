# {{project_name}}

> {{description}}

## Overview
**Trigger → action → output:** e.g. `Cloud Scheduler (daily 06:00) → Pub/Sub → function → BigQuery`
**Why serverless:** short, bursty or scheduled work; no server to run.

## Architecture
```mermaid
flowchart LR
    T[Trigger<br/>Scheduler / bucket / EventBridge] --> Q[Topic / event bus]
    Q -->|push, retries| F[Function]
    Q -.after N failures.-> D[(Dead-letter queue)]
    F --> O[(Output<br/>BigQuery / S3 / API)]
```

## Functions
| Function | Trigger | Does | Timeout / memory |
|---|---|---|---|
| `functions/{{project_slug}}` | | | |

## Getting started
```bash
cp .env.example .env
make setup
make test
make invoke EVENT=tests/events/pubsub.json   # run the logic on a sample event, no cloud needed
make serve                                    # run the real handler locally (see Makefile)
```

## Configuration
| Variable | Description |
|---|---|
| `ENV` | dev / staging / prod |
| `TARGET` | where results are written (table / bucket) |

## Events
Sample payloads in [`tests/events/`](tests/events/). Delivery is at-least-once: processing is keyed by event id.

## Deployment
Terraform in `terraform/`, deployed by `.github/workflows/deploy.yml`. Failed events land in the DLQ —
see [docs/runbook.md](docs/runbook.md) for replay.
