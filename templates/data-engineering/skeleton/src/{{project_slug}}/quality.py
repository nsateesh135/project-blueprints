"""Data quality gates. Raise to fail the run; the orchestrator then retries/alerts."""


class DataQualityError(Exception):
    pass


def check_not_empty(rows: list[dict]) -> None:
    if not rows:
        raise DataQualityError("no rows produced")


def check_unique(rows: list[dict], key: str) -> None:
    keys = [r[key] for r in rows]
    if len(keys) != len(set(keys)):
        raise DataQualityError(f"duplicate values in {key}")


def check_not_null(rows: list[dict], *cols: str) -> None:
    for c in cols:
        if any(r.get(c) in (None, "") for r in rows):
            raise DataQualityError(f"nulls in {c}")


def validate(rows: list[dict]) -> None:
    check_not_empty(rows)
    check_unique(rows, "id")
    check_not_null(rows, "id", "load_date")
