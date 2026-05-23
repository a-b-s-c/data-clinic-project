import pandas as pd

from quality.great_expectations.validate_raw import validate_dataframe

if __name__ == "__main__":
    df = pd.DataFrame(
        [
            {
                "event_id": "evt-1",
                "patient_id": "pt_10001",
                "service_id": "teleconsultation",
                "event_type": "appointment_booked",
                "score": 95,
            }
        ]
    )
    ok, meta = validate_dataframe("patient_engagement", df)
    if not ok:
        raise SystemExit(f"GE smoke failed: {meta}")
    print("GE smoke passed")
