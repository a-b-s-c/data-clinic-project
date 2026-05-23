# Data Product: diagnostic_assessment

## Ownership

- Domain team: Clinical Analytics
- Product owner: data-platform@digital-clinic.local

## Interface

### Inputs

- Patient engagement API events (`patient_events` topic)
- CSV exports: `diagnostic_assessment.csv`

### Outputs

- Bronze: `s3://<bucket>/bronze/diagnostic_assessment/...`
- Silver: `lakehouse.silver.patient_events`
- Gold: `lakehouse.gold.avg_score_by_service`
- Features: `lakehouse.gold.patient_features`

## SLA

- Freshness: <= 15 min for Bronze
- Availability: 99.5% monthly
- Quality gate: fail pipeline on critical expectation failures

## Quality Metrics

- Completeness: required fields not null >= 99.9%
- Uniqueness: duplicate `record_id` = 0
- Validity: `final_score` in [0, 100]

## Consumers

- Department dashboards (Cube.js)
- Risk scoring model (Feast)
