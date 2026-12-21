from {{project_slug}}.config import Settings
from {{project_slug}}.core import MemoryStore, process
from {{project_slug}}.events import Event

SETTINGS = Settings(env="test", target="t", log_level="INFO")


def test_process_ok():
    assert process(Event("1", "pubsub", {"a": 1}), SETTINGS, MemoryStore())["status"] == "ok"


def test_duplicate_event_is_not_processed_twice():
    store = MemoryStore()
    ev = Event("1", "pubsub", {})
    process(ev, SETTINGS, store)
    assert process(ev, SETTINGS, store)["status"] == "duplicate"
