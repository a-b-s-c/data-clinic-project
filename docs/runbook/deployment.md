# Deployment Runbook (Local)

## 0) Заполнение переменных

Файл: `/Users/qxar/site_csi/проект/.env`

```bash
cp /Users/qxar/site_csi/проект/.env.example \
   /Users/qxar/site_csi/проект/.env
```

Проверить значения:
- `S3_ENDPOINT=http://localhost:9002`
- `S3_ACCESS_KEY=minio`
- `S3_SECRET_KEY=minio12345`
- `S3_BUCKET=digital-clinic-data-lake-local`
- `KAFKA_BOOTSTRAP_SERVERS=localhost:9092`
- `CLICKHOUSE_*`
- `TELEGRAM_*` (опционально)

## 1) Поднять локальную инфраструктуру

```bash
cd /Users/qxar/site_csi/проект
docker compose -f docker-compose.local.yml up -d --build
```

Проверить сервисы:

- Airflow: `http://localhost:8080`
- MinIO: `http://localhost:9001`
- Grafana: `http://localhost:3000`

Пароль Airflow standalone:

```bash
docker compose -f docker-compose.local.yml logs airflow | rg standalone_admin_password -n
```

## 2) Ручной прогон CI стадий

```bash
cd /Users/qxar/site_csi/проект
python3 -m compileall orchestration quality processing feature_store analytics tests
pytest -q tests/unit tests/integration
python docs/scripts/run_ge_smoke.py
docker build -t udp-airflow:local -f orchestration/airflow/Dockerfile .
docker build -t udp-cube:local -f analytics/cube/Dockerfile .
```

## 3) Airflow

- Airflow поднимается из `docker-compose.local.yml` уже со смонтированной папкой `orchestration/airflow/dags`.
- Убедиться, что DAG `digital_clinic_raw_ingestion` виден в UI и запустить его вручную.

## 4) Spark jobs

```bash
python processing/spark/bronze_to_silver.py
python processing/spark/silver_to_gold.py
```

## 5) Feast

```bash
cd feature_store/feast_repo
feast apply
python materialize_features.py
python get_online_features.py
```

## 6) Cube.js + Streamlit

```bash
cd /Users/qxar/site_csi/проект/analytics/cube
npm install
npm run dev
```

В новом терминале:

```bash
cd /Users/qxar/site_csi/проект
streamlit run analytics/streamlit_app/app.py
```
