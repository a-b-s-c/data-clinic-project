from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))

from quality.great_expectations.validate_raw import validate_dataframe


def test_patient_engagement_validation_passes():
    df = pd.DataFrame(
        [
            {
                "event_id": "evt-1",
                "patient_id": "pt_10001",
                "service_id": "teleconsultation",
                "event_type": "teleconsultation_completed",
                "score": 77,
            }
        ]
    )
    ok, _ = validate_dataframe("patient_engagement", df)
    assert ok


def test_patient_engagement_validation_fails_on_score_range():
    df = pd.DataFrame(
        [
            {
                "event_id": "evt-1",
                "patient_id": "pt_10001",
                "service_id": "teleconsultation",
                "event_type": "teleconsultation_completed",
                "score": 177,
            }
        ]
    )
    ok, _ = validate_dataframe("patient_engagement", df)
    assert not ok
