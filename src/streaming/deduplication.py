from pyspark.sql import functions as F
from pyspark.sql.window import Window

from config.settings import (
    STREAMING_BRONZE_DIR,
    SILVER_DIR,
    QUARANTINE_DIR,
    KAFKA_TOPICS,
)

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger

logger = get_logger("StreamingDeduplication")


def write_delta(df, path):

    (
        df.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", True)
        .save(path.resolve().as_uri())
    )


def deduplicate_dataset(spark, dataset):

    source = (
        STREAMING_BRONZE_DIR / f"stream_{dataset}"
    )

    target = (
        SILVER_DIR / "streaming" / f"stream_{dataset}"
    )

    quarantine = (
        QUARANTINE_DIR / f"stream_rejected_{dataset}"
    )

    df = (
        spark.read
        .format("delta")
        .load(source.resolve().as_uri())
    )

    total_count = df.count()

    invalid = (
        df.filter(~F.col("_is_valid_event"))
        .withColumn(
            "_rejection_reason",
            F.lit("Invalid event")
        )
    )

    candidates = df.filter(F.col("_is_valid_event"))

    window = (
        Window.partitionBy("event_id")
        .orderBy(
            F.col("kafka_timestamp").asc(),
            F.col("topic").asc(),
            F.col("partition").asc(),
            F.col("offset").asc()
        )
    )

    ranked = candidates.withColumn(
        "_row_number",
        F.row_number().over(window)
    )

    unique = (
        ranked
        .filter(F.col("_row_number") == 1)
        .drop("_row_number")
        .persist()
    )

    duplicates = (
        ranked
        .filter(F.col("_row_number") > 1)
        .drop("_row_number")
        .withColumn(
            "_rejection_reason",
            F.lit("Duplicate event ID")
        )
    )

    rejected = (
        invalid
        .unionByName(duplicates)
        .persist()
    )

    try:

        unique_count = unique.count()
        rejected_count = rejected.count()
        duplicate_count = duplicates.count()
        invalid_count = invalid.count()

        assert total_count == (
            unique_count + rejected_count
        ), "Record reconciliation failed"

        write_delta(unique, target)
        write_delta(rejected, quarantine)

        logger.info(
            "%s | Total: %d | Unique: %d | "
            "Duplicates: %d | Invalid: %d",
            dataset,
            total_count,
            unique_count,
            duplicate_count,
            invalid_count
        )

    finally:

        unique.unpersist()
        rejected.unpersist()


def main():

    spark = get_spark_session(
        "DataNexus-Streaming-Deduplication"
    )

    try:

        for dataset in KAFKA_TOPICS:
            deduplicate_dataset(spark, dataset)

        logger.info(
            "Streaming deduplication completed successfully"
        )

    except Exception:

        logger.exception("Deduplication failed")
        raise

    finally:

        spark.stop()


if __name__ == "__main__":
    main()
