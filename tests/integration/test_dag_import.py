import importlib.util
from pathlib import Path

import pytest


@pytest.mark.skipif(
    importlib.util.find_spec("airflow") is None,
    reason="Airflow is not installed in current environment",
)
def test_dag_file_contains_expected_dag_id():
    dag_file = Path(__file__).resolve().parents[2] / "orchestration" / "airflow" / "dags" / "digital_clinic_ingestion_dag.py"
    content = dag_file.read_text(encoding="utf-8")
    assert "digital_clinic_raw_ingestion" in content
