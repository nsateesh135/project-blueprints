"""Transform: pure functions (records in, records out). This is where the unit tests focus."""


def transform(records: list[dict], run_date) -> list[dict]:
    out = []
    for r in records:
        if r.get("id") is None:
            continue
        out.append(
            {
                "id": str(r["id"]),
                "name": (r.get("name") or "").strip(),
                "load_date": run_date.isoformat(),
            }
        )
    return out
