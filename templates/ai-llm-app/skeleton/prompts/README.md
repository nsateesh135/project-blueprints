# Prompts

- One file per prompt and version: `<name>.v<N>.md`.
- Never edit a version that has shipped — copy to `v<N+1>`, change it, run `make evals`, then switch `PROMPT_VERSION`.
- Record why in the PR and, for big changes, an ADR.
