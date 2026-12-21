"""Loading data: the sample in git, SQL files, and (optionally) the warehouse."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT / "data" / "sample"
SQL_DIR = ROOT / "sql"


def load_sample(name: str) -> pd.DataFrame:
    """Read a CSV from data/sample/ (small, anonymised, committed)."""
    return pd.read_csv(SAMPLE_DIR / name)


def read_sql(name: str) -> str:
    """Return the text of sql/<name>."""
    return (SQL_DIR / name).read_text()


def run_query(sql: str) -> pd.DataFrame:
    """Run SQL against the warehouse. Pick one client, add it to pyproject.toml, and implement:

    BigQuery:  pandas_gbq.read_gbq(sql, project_id=os.environ["GCP_PROJECT"])
    Snowflake: snowflake.connector.connect(...).cursor().execute(sql).fetch_pandas_all()
    """
    raise NotImplementedError("choose a warehouse client")
