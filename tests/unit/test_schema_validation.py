import json
from pathlib import Path

from jsonschema import validate

ROOT = Path(__file__).resolve().parents[2]


def test_imaging_schema_valid_payload():
    schema = json.loads((ROOT / "schemas" / "imaging_events.schema.json").read_text())
    payload = {
        "event_id": "2f06c5ef-8c8e-4f72-9215-6d6e6cef5007",
        "event_type": "clinic_entry",
        "patient_id": "pt_12345",
        "department_id": "cardiology",
        "building_id": "A",
        "room_id": "R-101",
        "event_ts": "2026-05-20T10:00:00+00:00",
    }
    validate(instance=payload, schema=schema)


def test_patient_schema_valid_payload():
    schema = json.loads((ROOT / "schemas" / "patient_events.schema.json").read_text())
    payload = {
        "event_id": "9568e282-6acb-4439-9a0a-fc318a2f2572",
        "event_type": "appointment_booked",
        "patient_id": "pt_12345",
        "service_id": "teleconsultation",
        "department_id": "cardiology",
        "score": 85,
        "submission_ts": "2026-05-20T10:05:00+00:00",
    }
    validate(instance=payload, schema=schema)
