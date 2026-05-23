"""Programmatic Great Expectations checks for raw data."""

from __future__ import annotations

from typing import Dict, Tuple
from uuid import uuid4

import pandas as pd


EXPECTATIONS = {
    "patient_engagement": {
        "key_columns": ["event_id"],
        "required": ["event_id", "patient_id", "service_id", "event_type", "score"],
        "ranges": {"score": (0, 100)},
    },
    "imaging_workflow": {
        "key_columns": ["event_id"],
        "required": ["event_id", "patient_id", "building_id", "event_type", "event_ts"],
        "ranges": {},
    },
    "diagnostic_assessment": {
        "key_columns": ["record_id"],
        "required": ["record_id", "patient_id", "service_id", "treatment_cycle", "final_score"],
        "ranges": {"final_score": (0, 100)},
    },
}


def _build_dataset(df: pd.DataFrame):
    import great_expectations as gx

    # GX 0.18+/1.x: build an ephemeral Validator from an in-memory DataFrame.
    try:
        context = gx.get_context(mode="ephemeral")
    except TypeError:
        context = gx.get_context()

    sources_api = getattr(context, "data_sources", None) or getattr(context, "sources", None)
    if sources_api and hasattr(sources_api, "add_pandas"):
        datasource = sources_api.add_pandas(name=f"dq_pandas_{uuid4().hex[:8]}")
        asset = datasource.add_dataframe_asset(name="raw_df")
        batch_request = asset.build_batch_request(options={"dataframe": df})
        return context.get_validator(batch_request=batch_request)

    # Legacy fallback for very old GX builds.
    if hasattr(gx, "from_pandas"):
        return gx.from_pandas(df)
    raise RuntimeError("Unable to construct Great Expectations validator")


def validate_dataframe(domain: str, df: pd.DataFrame) -> Tuple[bool, Dict[str, object]]:
    spec = EXPECTATIONS[domain]
    dataset = _build_dataset(df)

    results = []
    for col in spec["required"]:
        results.append(dataset.expect_column_values_to_not_be_null(col))

    for col in spec["key_columns"]:
        results.append(dataset.expect_column_values_to_be_unique(col))

    for col, (min_v, max_v) in spec["ranges"].items():
        results.append(dataset.expect_column_values_to_be_between(col, min_value=min_v, max_value=max_v))

    success = True
    for r in results:
        if isinstance(r, dict):
            success = success and bool(r.get("success", False))
        else:
            success = success and bool(getattr(r, "success", False))

    return success, {"domain": domain, "checks": len(results)}
