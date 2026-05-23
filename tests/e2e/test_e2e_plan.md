# E2E Test Plan

1. Produce events into Kafka topics.
2. Run `window_aggregation.py` and verify ClickHouse rows in `analytics.campus_window_metrics`.
3. Trigger Airflow DAG `digital_clinic_raw_ingestion`.
4. Verify Bronze files in S3 bucket.
5. Run Spark jobs and verify Iceberg Gold tables.
6. Run Feast materialization and online retrieval.
7. Query Cube.js endpoint and validate measures/dimensions.
8. Open Streamlit UI and validate drill-down.
