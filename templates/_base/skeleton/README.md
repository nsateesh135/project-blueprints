# {{project_name}}

> {{description}}

<!-- Badges: CI status, license, Python version -->

## Overview
**Problem:** what this solves and for whom.
**Outcome:** what it produces (a table, an API, a dashboard, a model) and how success is measured.

## Architecture
See [docs/architecture.md](docs/architecture.md). One-line summary of the flow:
`source → processing → destination`

## Tech stack
| Layer | Tool | Why |
|---|---|---|
| | | |

## Getting started
### Prerequisites
- Python 3.12+ and [uv](https://docs.astral.sh/uv/)
- Docker (for the local container)

### Setup
```bash
cp .env.example .env      # fill in values
make setup                # install deps + pre-commit hooks
make test
```

### Run locally
```bash
make run                  # or: docker compose up
```

## Configuration
| Variable | Required | Description |
|---|---|---|
| | | |

## Project structure
```text
(keep it short — top two levels)
```

## Testing
`make test` — what's covered and how to add tests.

## Deployment
How it reaches dev / staging / prod. See [docs/runbook.md](docs/runbook.md).

## Roadmap
- [ ]

## License
See [LICENSE](LICENSE).
