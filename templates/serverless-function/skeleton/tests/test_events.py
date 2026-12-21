from {{project_slug}} import events


def test_pubsub_decodes_base64(load_event):
    ev = events.from_pubsub(load_event("pubsub.json"))
    assert ev.id == "1234567890"
    assert ev.payload == {"run_date": "2024-01-01"}


def test_gcs(load_event):
    ev = events.from_gcs(load_event("gcs.json"), event_id="e1")
    assert ev.payload["name"].endswith("file.csv")


def test_eventbridge(load_event):
    ev = events.from_eventbridge(load_event("eventbridge.json"))
    assert ev.payload == {"run_date": "2024-01-01"}


def test_s3_one_event_per_record(load_event):
    evs = events.from_s3(load_event("s3.json"))
    assert len(evs) == 1 and evs[0].payload["bucket"] == "my-landing-bucket"
