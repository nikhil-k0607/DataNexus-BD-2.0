from uuid import uuid4

from pyspark.sql import functions as F

from config.settings import (
    RAW_DIR,
    BRONZE_DIR,
    DATASETS,
)

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger


logger = get_logger("BronzePipeline")


def ingest_dataset(spark, name, config, batch_id):

    source_path = RAW_DIR / config["filename"]
    target_path = BRONZE_DIR / config["bronze_table"]

    if not source_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {source_path}"
        )

    logger.info("Processing dataset: %s", name)

    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", False)
        .option("multiLine", True)
        .option("escape", '"')
        .option("mode", "FAILFAST")
        .csv(source_path.resolve().as_uri())
    )

    df = (
        df
        .withColumn(
            "_ingestion_timestamp",
            F.current_timestamp()
        )
        .withColumn(
            "_source_file",
            F.lit(config["filename"])
        )
        .withColumn(
            "_dataset_name",
            F.lit(name)
        )
        .withColumn(
            "_batch_id",
            F.lit(batch_id)
        )
    )

    source_count = df.count()

    if source_count == 0:
        raise ValueError(f"Empty dataset: {name}")

    logger.info(
        "%s source records: %d",
        name,
        source_count
    )

    (
        df.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", True)
        .save(target_path.resolve().as_uri())
    )

    result = (
        spark.read
        .format("delta")
        .load(target_path.resolve().as_uri())
    )

    target_count = result.count()

    if source_count != target_count:
        raise RuntimeError(
            f"Record count mismatch for {name}"
        )

    logger.info(
        "%s successfully written: %d records",
        config["bronze_table"],
        target_count
    )

    return target_count


def run_bronze_pipeline():

    for config in DATASETS.values():
        path = RAW_DIR / config["filename"]

        if not path.is_file():
            raise FileNotFoundError(path)

    spark = get_spark_session("DataNexus-Bronze")

    batch_id = str(uuid4())

    total_records = 0

    try:

        logger.info("Bronze pipeline started")
        logger.info("Batch ID: %s", batch_id)

        for name, config in DATASETS.items():

            records = ingest_dataset(
                spark,
                name,
                config,
                batch_id
            )

            total_records += records

        logger.info(
            "Total ingested records: %d",
            total_records
        )

        logger.info(
            "Bronze pipeline completed successfully"
        )

    except Exception:

        logger.exception("Bronze pipeline failed")
        raise

    finally:

        spark.stop()


if __name__ == "__main__":
    run_bronze_pipeline()
