"""Load: idempotent writes. Re-running the same run_date must not duplicate data."""

import logging

log = logging.getLogger(__name__)


def load(rows: list[dict], target_table: str, run_date) -> None:
    """Overwrite the run_date partition (BigQuery: WRITE_TRUNCATE on table$YYYYMMDD) or MERGE on the key."""
    log.info("loading %d rows into %s for %s", len(rows), target_table, run_date)
    raise NotImplementedError("write to your warehouse here")
