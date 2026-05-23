"""Transform raw Bronze parquet into curated Silver Iceberg tables."""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("bronze_to_silver")
        .config("spark.sql.catalog.lakehouse", "org.apache.iceberg.spark.SparkCatalog")
        .config("spark.sql.catalog.lakehouse.type", "hadoop")
        .config("spark.sql.catalog.lakehouse.warehouse", "s3a://digital-clinic-data-lake-local/lakehouse")
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
        .getOrCreate()
    )


def main() -> None:
    spark = build_spark()

    patient_df = spark.read.parquet("s3a://digital-clinic-data-lake-local/bronze/patient_engagement/patient_events/")
    imaging_df = spark.read.parquet("s3a://digital-clinic-data-lake-local/bronze/imaging_workflow/imaging_events/")

    patient_clean = (
        patient_df.dropDuplicates(["event_id"])
        .withColumn("submission_ts", to_timestamp("submission_ts"))
        .filter((col("score") >= 0) & (col("score") <= 100))
    )
    imaging_clean = imaging_df.dropDuplicates(["event_id"]).withColumn("event_ts", to_timestamp("event_ts"))

    patient_clean.writeTo("lakehouse.silver.patient_events").using("iceberg").createOrReplace()
    imaging_clean.writeTo("lakehouse.silver.imaging_events").using("iceberg").createOrReplace()

    spark.stop()


if __name__ == "__main__":
    main()
