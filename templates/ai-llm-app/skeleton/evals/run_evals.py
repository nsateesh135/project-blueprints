"""Run the golden set against the real model and fail below EVAL_PASS_THRESHOLD.

Checks are simple string properties to start; add an LLM-judge or exact-match scorer per case type as needed.
Usage: uv run python evals/run_evals.py [path.jsonl]
"""

import json
import os
import sys
from pathlib import Path

from {{project_slug}}.llm import LLM
from {{project_slug}}.service import answer


def score(case: dict, text: str) -> bool:
    low = text.lower()
    return all(s.lower() in low for s in case.get("must_include", [])) and not any(
        s.lower() in low for s in case.get("must_not_include", [])
    )


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("golden.jsonl"))
    cases = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    threshold = float(os.getenv("EVAL_PASS_THRESHOLD", "0.9"))
    llm, passed, cost = LLM(), 0, 0.0
    for case in cases:
        r = answer(case["input"], llm)
        ok = score(case, r.text)
        passed += ok
        cost += r.cost_usd
        print(f"{'PASS' if ok else 'FAIL'}  {case['id']}")
    rate = passed / len(cases)
    print(f"\n{passed}/{len(cases)} passed ({rate:.0%}), threshold {threshold:.0%}, cost ${cost:.4f}")
    return 0 if rate >= threshold else 1


if __name__ == "__main__":
    sys.exit(main())
