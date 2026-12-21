"""Population Stability Index (PSI) between training and recent production inputs.
PSI < 0.1 stable · 0.1–0.2 watch · > 0.2 investigate / retrain. Run on a schedule and alert on > 0.2."""

import math


def psi(expected: list[float], actual: list[float], bins: int = 10) -> float:
    lo, hi = min(expected), max(expected)
    width = (hi - lo) / bins or 1.0

    def dist(values: list[float]) -> list[float]:
        counts = [0] * bins
        for v in values:
            counts[min(max(int((v - lo) / width), 0), bins - 1)] += 1
        return [max(c / len(values), 1e-6) for c in counts]

    e, a = dist(expected), dist(actual)
    return sum((ai - ei) * math.log(ai / ei) for ei, ai in zip(e, a, strict=True))
