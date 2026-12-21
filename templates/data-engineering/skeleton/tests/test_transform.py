import datetime as dt
import json
from pathlib import Path

from {{project_slug}}.transform import transform

FIXTURES = Path(__file__).parent / "fixtures"


def test_transform_cleans_and_drops_null_ids():
    records = json.loads((FIXTURES / "sample_records.json").read_text())
    rows = transform(records, dt.date(2024, 1, 1))
    assert [r["id"] for r in rows] == ["1", "2"]
    assert rows[0]["name"] == "Alice"
    assert all(r["load_date"] == "2024-01-01" for r in rows)
