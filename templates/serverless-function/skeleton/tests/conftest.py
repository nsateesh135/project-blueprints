import json
from pathlib import Path

import pytest

EVENTS = Path(__file__).parent / "events"


@pytest.fixture
def load_event():
    return lambda name: json.loads((EVENTS / name).read_text())
