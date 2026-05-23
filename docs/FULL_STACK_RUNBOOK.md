## 0) Что это поднимает
Локальный стек:
- Airflow (оркестрация)
- MinIO (S3-compatible Data Lake)
- Kafka + Zookeeper (стриминг)
- ClickHouse (OLAP)
- Grafana (дашборд)
- Cube.js (semantic layer)
- Streamlit (embedded analytics UI)

---

## 1) Предусловия
Нужно установить:
- Docker Desktop (запущен)
- Python 3.9+ (для Streamlit локально)
- `docker compose` (v2)

Рабочая папка проекта:
```bash
cd /Users/qxar/site_csi/проект
```

---

## 2) Поднять базовые контейнеры
```bash
docker compose -f docker-compose.local.yml up -d --build
docker compose -f docker-compose.local.yml ps
```

Проверка портов:
- Airflow: `http://127.0.0.1:8080`
- MinIO Console: `http://127.0.0.1:9001`
- ClickHouse HTTP: `http://127.0.0.1:8123`
- Grafana: `http://127.0.0.1:3000`

---

## 3) Airflow: первый вход и запуск DAG
### 3.1 Если не помните пароль admin
```bash
docker compose -f docker-compose.local.yml exec airflow airflow users list
```

### 3.2 Открыть UI
`http://127.0.0.1:8080`

### 3.3 Запустить DAG
- DAG: `digital_clinic_raw_ingestion`
- Включить toggle DAG
- Нажать Trigger (play)

### 3.4 Проверить логи задач (если нужно)
```bash
docker compose -f docker-compose.local.yml logs --tail=200 airflow
```

---

## 4) Построить Gold и features
```bash
docker compose -f docker-compose.local.yml exec airflow sh -lc 'cd /opt/project && python processing/spark/local_gold_builder.py'
```

Ожидаемо:
- `gold_avg_score_by_service rows=...`
- `gold_room_utilization rows=...`
- `patient_features rows=...`

---

## 5) Загрузить Gold CSV в ClickHouse (если не загрузилось автоматически)
```bash
docker compose -f docker-compose.local.yml exec clickhouse clickhouse-client --query "CREATE DATABASE IF NOT EXISTS analytics"

docker compose -f docker-compose.local.yml exec clickhouse clickhouse-client --query "CREATE TABLE IF NOT EXISTS analytics.gold_avg_score_by_service (service_id String, department_id String, avg_score Float64) ENGINE = MergeTree ORDER BY (department_id, service_id)"

docker compose -f docker-compose.local.yml exec clickhouse clickhouse-client --query "CREATE TABLE IF NOT EXISTS analytics.gold_room_utilization (department_id String, building_id String, room_id String, checkins UInt64) ENGINE = MergeTree ORDER BY (department_id, building_id, room_id)"

docker compose -f docker-compose.local.yml exec clickhouse clickhouse-client --query "TRUNCATE TABLE analytics.gold_avg_score_by_service"
docker compose -f docker-compose.local.yml exec clickhouse clickhouse-client --query "TRUNCATE TABLE analytics.gold_room_utilization"

docker compose -f docker-compose.local.yml exec -T clickhouse clickhouse-client --query "INSERT INTO analytics.gold_avg_score_by_service FORMAT CSVWithNames" < /Users/qxar/site_csi/проект/processing/spark/output/gold_avg_score_by_service.csv

docker compose -f docker-compose.local.yml exec -T clickhouse clickhouse-client --query "INSERT INTO analytics.gold_room_utilization FORMAT CSVWithNames" < /Users/qxar/site_csi/проект/processing/spark/output/gold_room_utilization.csv
```

Проверка:
```bash
docker compose -f docker-compose.local.yml exec clickhouse clickhouse-client --query "SELECT 'avg' AS t, count() FROM analytics.gold_avg_score_by_service UNION ALL SELECT 'room' AS t, count() FROM analytics.gold_room_utilization"
```

---

## 6) Realtime: генерация событий и оконная агрегация
### 6.1 Генератор событий в Kafka
```bash
docker compose -f docker-compose.local.yml exec airflow sh -lc 'cd /opt/project && KAFKA_BOOTSTRAP_SERVERS=kafka:29092 MAX_EVENTS=200 EVENT_SLEEP_SECONDS=0.05 python processing/realtime_simulator/event_generator.py'
```

### 6.2 Оконная агрегация
```bash
docker compose -f docker-compose.local.yml exec airflow sh -lc 'cd /opt/project && KAFKA_BOOTSTRAP_SERVERS=kafka:29092 CLICKHOUSE_ENABLED=0 WINDOW_SIZE_SECONDS=60 SLIDE_SECONDS=10 MAX_EMITS=3 python processing/flink/window_aggregation.py'
```

### 6.3 Проверка агрегатов в Kafka-топике
```bash
docker compose -f docker-compose.local.yml exec kafka kafka-console-consumer --bootstrap-server kafka:29092 --topic campus_metrics_windowed --from-beginning --max-messages 20
```

---

## 7) Grafana: запросы и импорт дашборда
### 7.1 Вход
`http://127.0.0.1:3000`

Если `admin/admin` не подходит:
```bash
docker compose -f docker-compose.local.yml exec grafana grafana-cli admin reset-admin-password admin
```
Логин: `admin`  
Пароль: `admin`

### 7.2 Выполнить SQL в Explore
1. `Explore`
2. Data source: `ClickHouse`
3. `Query type`: переключить `Random Walk` -> `SQL`
4. Выполнить:
```sql
SELECT now() AS ts, 1 AS ok
```
5. Основной realtime-запрос:
```sql
SELECT
  window_start AS t,
  sum(people_count) AS people
FROM analytics.campus_window_metrics
GROUP BY t
ORDER BY t
```

### 7.3 Импорт dashboard JSON
1. `Dashboards` -> `New` -> `Import`
2. `Upload JSON file`
3. Выбрать:
`/Users/qxar/site_csi/проект/monitoring/dashboards/realtime_metrics.json`
4. Назначить datasource: `ClickHouse`
5. `Import`

---

## 8) Cube.js + Streamlit (Semantic Layer + Embedded Analytics)
## 8.1 Создать пользователя cube в ClickHouse (один раз)
```bash
docker compose -f docker-compose.local.yml exec clickhouse clickhouse-client --query "CREATE USER IF NOT EXISTS cube IDENTIFIED WITH no_password"
docker compose -f docker-compose.local.yml exec clickhouse clickhouse-client --query "GRANT ALL ON analytics.* TO cube"
```

## 8.2 Запуск Cube.js контейнера
```bash
docker rm -f cube-local 2>/dev/null || true
DC_NETWORK=$(docker network ls --format '{{.Name}}' | rg '(^проект_default$|^digital-clinic_default$|^uni_data_platform_default$)' -m1)
[[ -n "$DC_NETWORK" ]] || { echo "Compose network not found"; exit 1; }
docker run -d --name cube-local \
  --network "$DC_NETWORK" \
  -p 4000:4000 -p 15432:15432 \
  -v /Users/qxar/site_csi/проект/analytics/cube:/cube/conf \
  -e CUBEJS_DEV_MODE=true \
  -e CUBEJS_SCHEMA_PATH=schema \
  -e CUBEJS_DB_TYPE=clickhouse \
  -e CUBEJS_DB_HOST=clickhouse \
  -e CUBEJS_DB_PORT=8123 \
  -e CUBEJS_DB_NAME=analytics \
  -e CUBEJS_DB_USER=cube \
  cubejs/cube
```

## 8.3 Запуск Streamlit
```bash
cd /Users/qxar/site_csi/проект
CUBE_API_URL=http://127.0.0.1:4000/cubejs-api/v1/load python3 -m streamlit run analytics/streamlit_app/app.py
```

UI:
- Cube API: `http://127.0.0.1:4000`
- Streamlit: `http://127.0.0.1:8501`

---

## 9) Локальный эквивалент CI-стадий (без GitLab запуска)
```bash
cd /Users/qxar/site_csi/проект

# tests (пример)
python3 -m pytest tests/unit -q

# quality checks (через Airflow/GE уже в DAG, можно повторять вручную по необходимости)
# build
docker compose -f docker-compose.local.yml build

# deploy-sim
docker compose -f docker-compose.local.yml up -d
```

---

## 11) Остановка
```bash
docker compose -f docker-compose.local.yml down
docker rm -f cube-local 2>/dev/null || true
```
