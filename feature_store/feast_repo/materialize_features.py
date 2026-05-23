from datetime import datetime, timedelta

from feast import FeatureStore

if __name__ == "__main__":
    store = FeatureStore(repo_path=".")
    end = datetime.utcnow()
    start = end - timedelta(days=3)
    store.materialize(start_date=start, end_date=end)
    print("Materialization done")
