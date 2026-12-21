"""Metric definitions — the single source of truth. Keep in sync with docs/metrics.md."""

import pandas as pd


def conversion_rate(conversions: float, users: float) -> float:
    """conversions / users; 0.0 when there are no users."""
    return float(conversions) / users if users else 0.0


def pct_change(new: float, old: float) -> float | None:
    """Relative change from old to new; None when old is 0 (undefined)."""
    if old == 0:
        return None
    return (new - old) / old


def conversion_by(df: pd.DataFrame, dim: str) -> pd.DataFrame:
    """Sum users and conversions by `dim` and compute conversion_rate, highest first."""
    g = df.groupby(dim, as_index=False)[["users", "conversions"]].sum()
    g["conversion_rate"] = g["conversions"] / g["users"].where(g["users"] != 0)
    return g.sort_values("conversion_rate", ascending=False, ignore_index=True)
