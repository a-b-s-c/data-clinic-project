"""Build Gold aggregates and patient feature table from Silver layer."""

from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, count, col


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("silver_to_gold")
        .config("spark.sql.catalog.lakehouse", "org.apache.iceberg.spark.SparkCatalog")
        .config("spark.sql.catalog.lakehouse.type", "hadoop")
        .config("spark.sql.catalog.lakehouse.warehouse", "s3a://digital-clinic-data-lake-local/lakehouse")
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
        .getOrCreate()
    )


def main() -> None:
    spark = build_spark()

    patient_events = spark.table("lakehouse.silver.patient_events")
    imaging_events = spark.table("lakehouse.silver.imaging_events")

    avg_score_by_service = patient_events.groupBy("service_id", "department_id").agg(avg("score").alias("avg_score"))
    room_utilization = imaging_events.groupBy("building_id", "room_id").agg(count("event_id").alias("checkins"))

    patient_features = (
        patient_events.groupBy("patient_id", "department_id")
        .agg(
            avg("score").alias("avg_score_30d"),
            count("event_id").alias("patient_activity_count_30d"),
        )
        .withColumn("risk_score", 100 - col("avg_score_30d"))
    )

    avg_score_by_service.writeTo("lakehouse.gold.avg_score_by_service").using("iceberg").createOrReplace()
    room_utilization.writeTo("lakehouse.gold.room_utilization").using("iceberg").createOrReplace()
    patient_features.writeTo("lakehouse.gold.patient_features").using("iceberg").createOrReplace()

    spark.stop()


if __name__ == "__main__":
    main()
