from datetime import timedelta

from feast import Entity, FeatureService, FeatureView, Field, FileSource
from feast.types import Float32, Int64, String

patient = Entity(name="patient_id", join_keys=["patient_id"])

patient_features_source = FileSource(
    path="data/patient_features.parquet",
    timestamp_field="event_timestamp",
)

patient_features_view = FeatureView(
    name="patient_features",
    entities=[patient],
    ttl=timedelta(days=2),
    schema=[
        Field(name="department_id", dtype=String),
        Field(name="avg_score_30d", dtype=Float32),
        Field(name="patient_activity_count_30d", dtype=Int64),
        Field(name="risk_score", dtype=Float32),
    ],
    online=True,
    source=patient_features_source,
)

patient_scoring_service = FeatureService(
    name="patient_scoring_service",
    features=[patient_features_view],
)
