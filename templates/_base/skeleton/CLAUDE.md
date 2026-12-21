# {{project_name}} — agent context

Blueprint: `{{template}}` (see `.blueprint.toml` for the current stage and waivers).
Before calling work "done" or "ready to deploy", run the blueprint audit (`make audit`) for the stage in
`.blueprint.toml` and mention any MUST gaps.

## Commands
- Setup: `make setup`
- Lint/format: `make lint` / `make fmt`
- Test: `make test`
- Run: `make run`

## Conventions
- Config comes from environment variables (documented in `.env.example`); never hard-code secrets.
- Add or update tests with every behaviour change.
- Record non-obvious design choices as an ADR in `docs/decisions/`.

## Don't
- Commit `.env`, credentials, data extracts, or local databases.
- Change CI/deploy config without saying so in the PR.
