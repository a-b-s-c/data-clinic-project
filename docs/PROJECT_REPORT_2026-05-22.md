# Digital Clinic Data Platform - Итоговый отчет

Дата: 22 May 2026  
Формат стенда: локальный (Docker Compose)  
Проект: `/Users/qxar/site_csi/проект`

## 1. Цель проекта
Собрать end-to-end Data Platform для кейса: от ingest данных до real-time метрик и embedded analytics, с observability и воспроизводимым запуском.

## 2. Выбранный подход
- Не использовать старые датасеты как финальные: только технические шаблоны.
- Собрать предметные потоки заново на синтетических/безопасных данных.
- Выполнить локальную демонстрацию всех обязательных частей.
- Сохранить `.gitlab-ci.yml` как проектный артефакт и показать локальный эквивалент CI стадий.

## 3. Архитектура решения
- Storage/Data Lake: MinIO (S3-compatible).
- Orchestration: Airflow (`digital_clinic_raw_ingestion`).
- Batch processing: локальные Spark-style трансформации для Gold/Features.
- Streaming: Kafka + window aggregation job.
- OLAP: ClickHouse.
- Monitoring: Grafana.
- Semantic Layer: Cube.js.
- Embedded UI: Streamlit.

## 4. Домены и Data Product
Домены:
- `diagnostic_assessment`
- `imaging_workflow`
- `patient_engagement`

Data Product (diagnostic_assessment):
- Контракт: схема, поля, owner, consumers, SLA.
- SLA: freshness/availability.
- Quality: completeness/uniqueness/validity.

Документы:
- `docs/data_products/diagnostic_assessment_product.md`
- `docs/adr/ADR-001-platform-architecture.md`

## 5. Выполнение частей задания

### Часть 1. DDD + IaC
Сделано:
- Домены определены и описаны.
- Terraform-структура подготовлена (`infra/terraform`).
- Оркестратор развернут локально (Airflow в Docker).
- Data Product спецификация оформлена.

### Часть 2. ETL/ELT + Observability
Сделано:
- Airflow DAG загружает данные в Raw/Bronze.
- Валидации GE подключены (уникальность/диапазоны/обязательные поля).
- Retry и failure-alert hooks реализованы.
- Lineage manifest формируется.

### Часть 3. Lakehouse + Feature Store
Сделано:
- Bronze/Silver/Gold логика реализована локально.
- Построены агрегаты Gold.
- Выделена таблица признаков `patient_features`.
- Feast-репозиторий присутствует и готов к materialization.

### Часть 4. Realtime + Dashboard
Сделано:
- Генератор событий пишет в Kafka (`imaging_events`, `patient_events`).
- Window aggregation формирует скользящие агрегаты.
- Результат проверен в Kafka/ClickHouse.
- Grafana подключена к ClickHouse.

### Часть 5. Semantic Layer + Embedded Analytics
Сделано:
- Cube.js развернут и настроен.
- Схемы `DiagnosticAssessment`, `ImagingWorkflow` активны.
- Streamlit UI запрашивает KPI через Cube API.
- Drill-down (Department -> Care Cohort) отображается.

### Часть 6. CI/CD + защита
Сделано:
- `.gitlab-ci.yml` подготовлен в репозитории.
- Локальный эквивалент стадий CI оформлен в runbook.
- Документация и demo script подготовлены.

## 6. Доказательства (скриншоты)
Использованные скриншоты:
- `docs/assets/screenshots/airflow_login.png`
- `docs/assets/screenshots/airflow_dag_running.png`
- `docs/assets/screenshots/spark_gold_builder_output.png`
- `docs/assets/screenshots/clickhouse_load_checks.png`
- `docs/assets/screenshots/realtime_event_generator.png`
- `docs/assets/screenshots/realtime_windowed_metrics_kafka.png`
- `docs/assets/screenshots/grafana_query_view.png`
- `docs/assets/screenshots/streamlit_embedded_analytics.png`

## 7. Как выполнить запрос в Grafana (Explore)
1. Открыть `http://127.0.0.1:3000`.
2. Перейти: `Explore`.
3. В datasource выбрать `ClickHouse`.
4. В поле `Query type` переключить `Random Walk` -> `SQL`.
5. Выполнить тестовый запрос:

```sql
SELECT now() AS ts, 1 AS ok
```

6. Выполнить запрос по realtime-метрикам:

```sql
SELECT
  window_start AS t,
  sum(people_count) AS people
FROM analytics.campus_window_metrics
GROUP BY t
ORDER BY t
```

## 8. Как импортировать дашборд в Grafana
1. Открыть `Dashboards` -> `New` -> `Import`.
2. Нажать `Upload JSON file`.
3. Выбрать файл:
   `/Users/qxar/site_csi/проект/monitoring/dashboards/realtime_metrics.json`
4. В поле datasource выбрать `ClickHouse`.
5. Нажать `Import`.

## 9. Готовые артефакты
- Презентация: `docs/presentation/Uni_Data_Platform_Defense_2026-05-22.pptx`
- Отчет: `docs/PROJECT_REPORT_2026-05-22.md`
- Runbook: `docs/runbook/deployment.md`, `docs/runbook/local_ci_demo.md`
- ADR/Data Product: `docs/adr/*`, `docs/data_products/*`

## 10. Вывод
Собран работоспособный локальный прототип современной data platform с batch, realtime, observability, semantic layer и embedded analytics. 
