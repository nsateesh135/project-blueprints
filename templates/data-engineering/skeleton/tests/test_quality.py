import pytest

from {{project_slug}}.quality import DataQualityError, validate


def test_validate_rejects_duplicates():
    with pytest.raises(DataQualityError):
        validate([{"id": "1", "load_date": "d"}, {"id": "1", "load_date": "d"}])


def test_validate_accepts_clean_rows():
    validate([{"id": "1", "load_date": "d"}])
