"""Entry point: python -m {{project_slug}}.pipeline"""

import logging

from .config import load_settings
from .extract import extract
from .load import load
from .quality import validate
from .transform import transform


def main() -> None:
    s = load_settings()
    logging.basicConfig(level=s.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    raw = extract(s.source_url, s.run_date)
    rows = transform(raw, s.run_date)
    validate(rows)
    load(rows, s.target_table, s.run_date)


if __name__ == "__main__":
    main()
