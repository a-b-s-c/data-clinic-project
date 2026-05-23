# Demo Scenario (Local)

1. Поднять локальный stack (`docker-compose.local.yml`).
2. Сгенерировать события в Kafka (`event_generator.py`).
3. Запустить realtime aggregation (`window_aggregation.py`).
4. Запустить DAG `digital_clinic_raw_ingestion`.
5. Выполнить Spark Bronze->Silver->Gold.
6. Выполнить Feast materialization + online retrieval.
7. Открыть Grafana panel и Streamlit UI с drill-down.
8. Показать Telegram alert (если токен настроен).
