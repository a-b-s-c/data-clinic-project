"""Sliding-window aggregation job using kafka-python runtime wrapper.

This file keeps the job executable in plain Python environments while
preserving Flink-like window semantics for local tests.
"""

from __future__ import annotations

import json
import os
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from kafka import KafkaConsumer, KafkaProducer

try:
    import clickhouse_connect  # type: ignore
except Exception:
    clickhouse_connect = None

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
INPUT_TOPIC = "imaging_events"
FALLBACK_OUTPUT_TOPIC = "campus_metrics_windowed"
WINDOW_SIZE_SECONDS = int(os.getenv("WINDOW_SIZE_SECONDS", "300"))  # 5 min default
SLIDE_SECONDS = int(os.getenv("SLIDE_SECONDS", "30"))
CLICKHOUSE_ENABLED = os.getenv("CLICKHOUSE_ENABLED", "1") == "1"
MAX_EMITS = int(os.getenv("MAX_EMITS", "0"))


@dataclass
class WindowMetric:
    window_start: str
    window_end: str
    building_id: str
    people_count: int


def floor_ts(ts: float, step: int) -> float:
    return ts - (ts % step)


def to_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def run() -> None:
    consumer = KafkaConsumer(
        INPUT_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP,
        value_deserializer=lambda b: json.loads(b.decode("utf-8")),
        auto_offset_reset="latest",
        enable_auto_commit=True,
        consumer_timeout_ms=1000,
    )
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )

    ch = None
    if CLICKHOUSE_ENABLED and clickhouse_connect is not None:
        try:
            ch = clickhouse_connect.get_client(host="localhost", port=8123)
            ch.command(
                """
                CREATE TABLE IF NOT EXISTS analytics.campus_window_metrics (
                  window_start DateTime,
                  window_end DateTime,
                  building_id String,
                  people_count UInt64
                ) ENGINE = MergeTree
                ORDER BY (window_start, building_id)
                """
            )
        except Exception:
            ch = None
    emitted = 0

    events = []
    last_emit = time.time()
    print("Started streaming aggregation")

    while True:
        for message in consumer:
            events.append(message.value)

        now = time.time()
        if now - last_emit < SLIDE_SECONDS:
            continue

        win_end = floor_ts(now, SLIDE_SECONDS)
        win_start = win_end - WINDOW_SIZE_SECONDS

        counts = defaultdict(int)
        for event in events:
            ts = datetime.fromisoformat(event["event_ts"]).timestamp()
            if win_start <= ts <= win_end and event["event_type"] == "clinic_entry":
                counts[event["building_id"]] += 1

        metrics = [
            WindowMetric(
                window_start=to_iso(win_start),
                window_end=to_iso(win_end),
                building_id=b,
                people_count=c,
            )
            for b, c in counts.items()
        ]

        for metric in metrics:
            payload = metric.__dict__
            if ch:
                ch.insert(
                    "analytics.campus_window_metrics",
                    [[metric.window_start, metric.window_end, metric.building_id, metric.people_count]],
                    column_names=["window_start", "window_end", "building_id", "people_count"],
                )
            else:
                producer.send(FALLBACK_OUTPUT_TOPIC, payload)
            emitted += 1

        cutoff = datetime.now(timezone.utc) - timedelta(seconds=WINDOW_SIZE_SECONDS * 2)
        events = [e for e in events if datetime.fromisoformat(e["event_ts"]) >= cutoff]
        last_emit = now
        if MAX_EMITS > 0 and emitted >= MAX_EMITS:
            producer.flush()
            break


if __name__ == "__main__":
    run()
