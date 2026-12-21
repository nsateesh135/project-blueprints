import pytest

from {{project_slug}}.data import load_sample
from {{project_slug}}.metrics import conversion_by, conversion_rate, pct_change


def test_conversion_rate():
    assert conversion_rate(5, 100) == 0.05
    assert conversion_rate(5, 0) == 0.0


def test_pct_change():
    assert pct_change(110, 100) == pytest.approx(0.10)
    assert pct_change(1, 0) is None


def test_conversion_by_channel_on_sample():
    df = conversion_by(load_sample("events.csv"), "channel")
    assert set(df.columns) == {"channel", "users", "conversions", "conversion_rate"}
    assert df["conversion_rate"].is_monotonic_decreasing
