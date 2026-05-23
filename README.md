# Digital Clinic Data Platform 

End-to-end учебная платформа данных для кейса `Digital Clinic` без платных облачных сервисов.

- Batch ingestion и DQ в `Airflow + Great Expectations`
- Lakehouse в `MinIO (S3-compatible) + Apache Iceberg + Spark`
- Feature Store в `Feast`
- Realtime pipeline в `Kafka + Flink`
- Realtime analytics в `ClickHouse + Grafana`
- Semantic layer в `Cube.js`
- Embedded analytics UI в `Streamlit`
- CI pipeline в `GitHub Actions` (`.github/workflows/ci.yml`)
- CD pipeline публикации образов в `GHCR` (`.github/workflows/cd-release.yml`)
- `.gitlab-ci.yml` сохранен как legacy-пайплайн для локальных/runner-этапов

## Домены (адаптировано под Digital Clinic)

- `diagnostic_assessment`
- `imaging_workflow`
- `patient_engagement`

## Структура

- `orchestration/airflow` — DAG и callbacks
- `quality/great_expectations` — проверки качества
- `processing/spark` — Bronze/Silver/Gold и features
- `processing/flink` — streaming windows
- `processing/realtime_simulator` — генератор событий
- `feature_store/feast_repo` — определения признаков
- `analytics/cube` — semantic layer
- `analytics/streamlit_app` — embedded analytics UI
- `schemas` — JSON схемы событий
- `docs` — ADR, Data Product, runbook, demo

## Локальный запуск

1. Поднять сервисы:

```bash
docker compose -f docker-compose.local.yml up -d --build
```

2. Скопировать env:

```bash
cp .env.example .env
```

3. Открыть сервисы:

- Airflow: `http://localhost:8080`
- MinIO Console: `http://localhost:9001` (`minio` / `minio12345`)
- Grafana: `http://localhost:3000`

Пароль Airflow standalone можно посмотреть в логах:

```bash
docker compose -f docker-compose.local.yml logs airflow | rg standalone_admin_password -n
```

4. Запустить генератор событий:

```bash
python processing/realtime_simulator/event_generator.py
```

5. Запустить streaming aggregation:

```bash
python processing/flink/window_aggregation.py
```

6. Прогнать проверки:

```bash
python3 -m compileall orchestration quality processing feature_store analytics tests
pytest -q tests/unit tests/integration
python docs/scripts/run_ge_smoke.py
```

## Ручной прогон CI-стадий

```bash
cd /Users/qxar/site_csi/проект
python3 -m compileall orchestration quality processing feature_store analytics tests
pytest -q tests/unit tests/integration
python docs/scripts/run_ge_smoke.py
docker build -t udp-airflow:local -f orchestration/airflow/Dockerfile .
docker build -t udp-cube:local -f analytics/cube/Dockerfile .
```
