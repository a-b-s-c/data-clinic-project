# Local CI Demo

## Goal

Подтвердить выполнение требований CI/CD локальным ручным прогоном стадий.

## Logic

1. `.gitlab-ci.yml` хранится в репозитории как спецификация pipeline.
2. Для демонстрации с ноутбука стадии выполняются вручную командами.

## Commands

```bash
cd /Users/qxar/site_csi/проект
python3 -m compileall orchestration quality processing feature_store analytics tests
pytest -q tests/unit tests/integration
python docs/scripts/run_ge_smoke.py
docker build -t udp-airflow:local -f orchestration/airflow/Dockerfile .
docker build -t udp-cube:local -f analytics/cube/Dockerfile .
```

## Stage Mapping

- GitLab `validate/test/quality/build/deploy_sim` -> ручной локальный прогон эквивалентных шагов.
- `deploy_sim` в pipeline реализован как офлайн-проверка k8s манифестов (`apiVersion/kind/metadata`) без подключения к кластеру.

## Expected Outcome

- Логи показывают прохождение стадий и выявляют недостающие зависимости окружения.
- Такой прогон используется как pre-flight проверка перед запуском pipeline.
