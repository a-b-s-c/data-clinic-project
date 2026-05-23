from feast import FeatureStore

if __name__ == "__main__":
    store = FeatureStore(repo_path=".")
    rows = [{"patient_id": "pt_10001"}, {"patient_id": "pt_10002"}]
    result = store.get_online_features(
        features=[
            "patient_features:avg_score_30d",
            "patient_features:patient_activity_count_30d",
            "patient_features:risk_score",
        ],
        entity_rows=rows,
    ).to_dict()
    print(result)
