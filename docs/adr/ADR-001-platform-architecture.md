# ADR-001: Digital Clinic Data Platform Architecture

- Date: 2026-05-20
- Status: Accepted

## Decision

Build a local-first platform using Docker services + Airflow + Spark Iceberg + Kafka/Flink + Feast + Cube.js.

## Context

Нужен единый учебный контур, покрывающий batch, streaming, feature serving, semantic layer, observability и CI/CD без платных cloud-зависимостей.

## Consequences

- Плюсы: полностью воспроизводимо на ноутбуке, без billing.
- Минусы: ограниченная масштабируемость по сравнению с managed cloud.
