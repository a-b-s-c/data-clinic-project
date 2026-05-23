"""Airflow DAG: ingest patient API + CSV exports to Bronze S3 Parquet with DQ."""

from __future__ import annotations

import json
import os
import random
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

import boto3
import pandas as pd
from airflow import DAG
from airflow.datasets import Dataset
from airflow.decorators import task

DAG_DIR = Path(__file__).resolve().parent
# /opt/project/orchestration/airflow/dags -> /opt/project
PROJECT_ROOT = DAG_DIR.parents[2]
sys.path.append(str(PROJECT_ROOT))

from orchestration.airflow.plugins.alerts import send_telegram_alert
from quality.great_expectations.validate_raw import validate_dataframe


default_args = {
    "owner": "data-platform",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "on_failure_callback": send_telegram_alert,
}

S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://localhost:9002")
S3_REGION = os.getenv("S3_REGION", "us-east-1")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "minio")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "minio12345")
S3_BUCKET = os.getenv("S3_BUCKET", "digital-clinic-data-lake-local")

s3_client = boto3.client(
    "s3",
    endpoint_url=S3_ENDPOINT,
    region_name=S3_REGION,
    aws_access_key_id=S3_ACCESS_KEY,
    aws_secret_access_key=S3_SECRET_KEY,
)


def _upload_parquet(df: pd.DataFrame, domain: str, source_name: str) -> str:
    run_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    key = f"bronze/{domain}/event_date={run_date}/{source_name}.parquet"
    local_tmp = Path("/tmp") / f"{source_name}.parquet"
    df.to_parquet(local_tmp, index=False)
    with open(local_tmp, "rb") as file_obj:
        s3_client.upload_fileobj(file_obj, S3_BUCKET, key)
    return f"s3://{S3_BUCKET}/{key}"


with DAG(
    dag_id="digital_clinic_raw_ingestion",
    start_date=datetime(2026, 5, 1),
    schedule_interval="*/15 * * * *",
    catchup=False,
    default_args=default_args,
    tags=["digital-clinic", "data-mesh", "bronze"],
) as dag:

    @task(outlets=[Dataset(f"s3://{S3_BUCKET}/bronze/patient_engagement/patient_events")])
    def simulate_patient_api() -> Dict[str, str]:
        events: List[Dict[str, object]] = []
        for _ in range(30):
            events.append(
                {
                    "event_id": str(uuid.uuid4()),
                    "event_type": random.choice(["appointment_booked", "teleconsultation_completed", "portal_login"]),
                    "patient_id": f"pt_{random.randint(10000, 99999)}",
                    "service_id": random.choice(["teleconsultation", "lab_panel", "mri_screening", "chronic_followup"]),
                    "department_id": random.choice(["cardiology", "neurology", "radiology"]),
                    "score": round(random.uniform(50, 100), 2),
                    "submission_ts": datetime.now(timezone.utc).isoformat(),
                }
            )
        path = Path("/tmp/patient_events.json")
        path.write_text(json.dumps(events), encoding="utf-8")
        return {"json_path": str(path)}

    @task
    def ingest_patient_to_bronze(payload: Dict[str, str]) -> Dict[str, str]:
        df = pd.read_json(payload["json_path"])
        ok, meta = validate_dataframe("patient_engagement", df)
        if not ok:
            raise ValueError(f"Great Expectations checks failed: {meta}")
        uri = _upload_parquet(df, "patient_engagement", "patient_events")
        return {"uri": uri, "rows": str(len(df))}

    @task(outlets=[Dataset(f"s3://{S3_BUCKET}/bronze/diagnostic_assessment/diagnostic_assessment")])
    def ingest_diagnostic_csv() -> Dict[str, str]:
        csv_path = DAG_DIR.parent / "include" / "csv" / "diagnostic_assessment.csv"
        df = pd.read_csv(csv_path)
        ok, meta = validate_dataframe("diagnostic_assessment", df)
        if not ok:
            raise ValueError(f"Great Expectations checks failed: {meta}")
        uri = _upload_parquet(df, "diagnostic_assessment", "diagnostic_assessment")
        return {"uri": uri, "rows": str(len(df))}

    @task(outlets=[Dataset(f"s3://{S3_BUCKET}/bronze/imaging_workflow/imaging_events")])
    def ingest_imaging_csv() -> Dict[str, str]:
        csv_path = DAG_DIR.parent / "include" / "csv" / "imaging_workflow.csv"
        df = pd.read_csv(csv_path)
        ok, meta = validate_dataframe("imaging_workflow", df)
        if not ok:
            raise ValueError(f"Great Expectations checks failed: {meta}")
        uri = _upload_parquet(df, "imaging_workflow", "imaging_events")
        return {"uri": uri, "rows": str(len(df))}

    @task
    def write_lineage_manifest(
        patient_meta: Dict[str, str],
        diagnostic_meta: Dict[str, str],
        imaging_meta: Dict[str, str],
    ) -> str:
        manifest = {
            "run_ts": datetime.now(timezone.utc).isoformat(),
            "lineage": [
                {"source": "simulated_patient_api", "target": patient_meta["uri"], "layer": "bronze"},
                {"source": "diagnostic_assessment.csv", "target": diagnostic_meta["uri"], "layer": "bronze"},
                {"source": "imaging_workflow.csv", "target": imaging_meta["uri"], "layer": "bronze"},
            ],
        }
        out_path = DAG_DIR.parent / "include" / "lineage" / "lineage_manifest.json"
        out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        return str(out_path)

    patient = ingest_patient_to_bronze(simulate_patient_api())
    diagnostic = ingest_diagnostic_csv()
    imaging = ingest_imaging_csv()
    write_lineage_manifest(patient, diagnostic, imaging)
