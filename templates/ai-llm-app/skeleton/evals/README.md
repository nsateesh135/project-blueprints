# Evals

- `golden.jsonl`: one case per line — `id`, `input`, `must_include`, `must_not_include`.
- Add a case for every bug and every production failure (anonymised).
- `make evals` runs against the real model and costs tokens; CI runs it on PRs that touch prompts/ or src/.
- Keep adversarial / prompt-injection cases (`inject-*`) in the set.
