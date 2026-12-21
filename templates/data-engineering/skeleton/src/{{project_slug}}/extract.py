"""Extract: talk to the source. Keep it thin — no business logic here."""

import logging

log = logging.getLogger(__name__)


def extract(source_url: str, run_date) -> list[dict]:
    """Return raw records for run_date. Add pagination, retries (tenacity) and rate limiting here."""
    log.info("extracting %s for %s", source_url, run_date)
    raise NotImplementedError("call your API / SFTP / DB here")
