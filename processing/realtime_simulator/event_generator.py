"""Generate synthetic imaging and patient events into Kafka topics."""

from __future__ import annotations

import json
import os
import random
import time
import uuid
from datetime import datetime, timezone
from typing import Dict

from kafka import KafkaProducer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
TOPIC_IMAGING = "imaging_events"
TOPIC_PATIENT = "patient_events"
SLEEP_SECONDS = float(os.getenv("EVENT_SLEEP_SECONDS", "0.2"))
MAX_EVENTS = int(os.getenv("MAX_EVENTS", "0"))

DEPARTMENTS = ["neurology", "radiology", "oncology", "cardiology"]
BUILDINGS = ["A", "B", "C", "D"]
SERVICES = ["teleconsultation", "lab_panel", "mri_screening", "chronic_followup"]


producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def patient_id() -> str:
    return f"st_{random.randint(10000, 99999)}"


def imaging_event() -> Dict[str, object]:
    return {
        "event_id": str(uuid.uuid4()),
        "event_type": random.choice(["clinic_entry", "clinic_exit", "room_checkin"]),
        "patient_id": patient_id(),
        "department_id": random.choice(DEPARTMENTS),
        "building_id": random.choice(BUILDINGS),
        "room_id": f"R-{random.randint(100, 499)}",
        "event_ts": iso_now(),
    }


def patient_event() -> Dict[str, object]:
    return {
        "event_id": str(uuid.uuid4()),
        "event_type": random.choice(["appointment_booked", "teleconsultation_completed", "portal_login"]),
        "patient_id": patient_id(),
        "service_id": random.choice(SERVICES),
        "department_id": random.choice(DEPARTMENTS),
        "score": round(random.uniform(40, 100), 2),
        "submission_ts": iso_now(),
    }


if __name__ == "__main__":
    print("Streaming events to Kafka topics imaging_events + patient_events")
    sent = 0
    while True:
        i_event = imaging_event()
        p_event = patient_event()
        producer.send(TOPIC_IMAGING, i_event)
        producer.send(TOPIC_PATIENT, p_event)
        print(f"imaging={i_event['event_id']} patient={p_event['event_id']}")
        sent += 1
        if MAX_EVENTS > 0 and sent >= MAX_EVENTS:
            producer.flush()
            break
        time.sleep(SLEEP_SECONDS)
