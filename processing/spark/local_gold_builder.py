"""Build Gold tables and feature file from Bronze parquet in local Docker stack.

This is a local demo fallback when Spark/Feast CLI are not installed on host.
"""

from __future__ import annotations

import io
import os
from datetime import datetime, timezone
from pathlib import Path

import boto3
import pandas as pd
import requests

S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://minio:9000")
S3_REGION = os.getenv("S3_REGION", "us-east-1")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "minio")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "minio12345")
S3_BUCKET = os.getenv("S3_BUCKET", "digital-clinic-data-lake-local")

CLICKHOUSE_URL = os.getenv("CLICKHOUSE_HTTP_URL", "http://clickhouse:8123")
CLICKHOUSE_USER = os.getenv("CLICKHOUSE_USER", "default")
CLICKHOUSE_PASSWORD = os.getenv("CLICKHOUSE_PASSWORD", "")


def s3_client():
    return boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT,
        region_name=S3_REGION,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
    )


def load_parquet_prefix(prefix: str) -> pd.DataFrame:
    s3 = s3_client()
    objects = s3.list_objects_v2(Bucket=S3_BUCKET, Prefix=prefix).get("Contents", [])
    frames = []
    for obj in objects:
        key = obj["Key"]
        if not key.endswith(".parquet"):
            continue
        body = s3.get_object(Bucket=S3_BUCKET, Key=key)["Body"].read()
        frames.append(pd.read_parquet(io.BytesIO(body)))
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def ch_query(sql: str, data: str | None = None) -> None:
    response = requests.post(
        CLICKHOUSE_URL,
        params={"query": sql},
        data=data,
        auth=(CLICKHOUSE_USER, CLICKHOUSE_PASSWORD),
        timeout=30,
    )
    response.raise_for_status()


def ch_insert_df(table: str, columns: list[str], frame: pd.DataFrame) -> None:
    if frame.empty:
        return
    csv_payload = frame.to_csv(index=False, header=False)
    sql = f"INSERT INTO analytics.{table} ({', '.join(columns)}) FORMAT CSV"
    ch_query(sql, data=csv_payload)


def main() -> None:
    diagnostic = load_parquet_prefix("bronze/diagnostic_assessment/")
    imaging = load_parquet_prefix("bronze/imaging_workflow/")
    patient = load_parquet_prefix("bronze/patient_engagement/")

    if diagnostic.empty or imaging.empty or patient.empty:
        raise RuntimeError(
            "Bronze data is empty. Run Airflow DAG digital_clinic_raw_ingestion first."
        )

    avg_score_by_service = (
        diagnostic.groupby(["service_id", "department_id"], as_index=False)["final_score"]
        .mean()
        .rename(columns={"final_score": "avg_score"})
    )

    room_utilization = (
        imaging.groupby(["department_id", "building_id", "room_id"], as_index=False)["event_id"]
        .count()
        .rename(columns={"event_id": "checkins"})
    )

    patient_features = (
        patient.groupby(["patient_id", "department_id"], as_index=False)
        .agg(
            avg_score_30d=("score", "mean"),
            patient_activity_count_30d=("event_id", "count"),
        )
        .assign(risk_score=lambda d: 100 - d["avg_score_30d"])
    )
    patient_features["event_timestamp"] = datetime.now(timezone.utc).isoformat()

    out_dir = Path("/opt/project/processing/spark/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    avg_score_by_service[["service_id", "department_id", "avg_score"]].to_csv(
        out_dir / "gold_avg_score_by_service.csv", index=False
    )
    room_utilization[["department_id", "building_id", "room_id", "checkins"]].to_csv(
        out_dir / "gold_room_utilization.csv", index=False
    )

    try:
        ch_query("CREATE DATABASE IF NOT EXISTS analytics")
        ch_query(
            """
            CREATE TABLE IF NOT EXISTS analytics.gold_avg_score_by_service (
                service_id String,
                department_id String,
                avg_score Float64
            ) ENGINE = MergeTree
            ORDER BY (department_id, service_id)
            """
        )
        ch_query(
            """
            CREATE TABLE IF NOT EXISTS analytics.gold_room_utilization (
                department_id String,
                building_id String,
                room_id String,
                checkins UInt64
            ) ENGINE = MergeTree
            ORDER BY (department_id, building_id, room_id)
            """
        )
        ch_query("TRUNCATE TABLE analytics.gold_avg_score_by_service")
        ch_query("TRUNCATE TABLE analytics.gold_room_utilization")

        ch_insert_df(
            "gold_avg_score_by_service",
            ["service_id", "department_id", "avg_score"],
            avg_score_by_service[["service_id", "department_id", "avg_score"]],
        )
        ch_insert_df(
            "gold_room_utilization",
            ["department_id", "building_id", "room_id", "checkins"],
            room_utilization[["department_id", "building_id", "room_id", "checkins"]],
        )
        print("ClickHouse load: OK")
    except Exception as exc:
        print(f"ClickHouse load skipped: {exc}")

    out_path = "/opt/project/feature_store/feast_repo/data/patient_features.parquet"
    patient_features.to_parquet(out_path, index=False)

    print(f"gold_avg_score_by_service rows={len(avg_score_by_service)}")
    print(f"gold_room_utilization rows={len(room_utilization)}")
    print(f"gold csv output -> {out_dir}")
    print(f"patient_features rows={len(patient_features)} -> {out_path}")


if __name__ == "__main__":
    main()
