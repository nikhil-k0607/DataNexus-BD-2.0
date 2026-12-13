from pyspark.sql import functions as F

from config.settings import (
    BRONZE_DIR,
    SILVER_DIR,
    QUARANTINE_DIR,
)

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger

from src.processing.silver.transformations import (
    transform_stocks,
    transform_energy,
    transform_esg,
)

from src.validation.data_quality import (
    validate_stocks,
    validate_energy,
    validate_esg,
    apply_quality_rules,
)

logger = get_logger("SilverPipeline")

PIPELINES = {
    "stocks": {
        "transform": transform_stocks,
        "validate": validate_stocks,
        "keys": ["symbol", "date"],
    },
    "renewable_energy": {
        "transform": transform_energy,
        "validate": validate_energy,
        "keys": ["country_code", "year", "technology"],
    },
    "esg": {
        "transform": transform_esg,
        "validate": validate_esg,
        "keys": ["symbol", "rating_date"],
    },
}


def write_delta(df, path):

    (
        df.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", True)
        .save(path.resolve().as_uri())
    )


def process_dataset(spark, name, pipeline):

    source = BRONZE_DIR / f"bronze_{name}"
    target = SILVER_DIR / f"silver_{name}"
    quarantine = QUARANTINE_DIR / f"rejected_{name}"

    logger.info("Processing: %s", name)

    df = (
        spark.read
        .format("delta")
        .load(source.resolve().as_uri())
    )

    source_count = df.count()

    transformed = pipeline["transform"](df)

    valid, rejected = apply_quality_rules(
        transformed,
        pipeline["validate"](transformed),
        pipeline["keys"]
    )

    valid = valid.withColumn(
        "_processed_timestamp",
        F.current_timestamp()
    ).persist()

    rejected = rejected.persist()

    try:

        valid_count = valid.count()
        rejected_count = rejected.count()

        if source_count != valid_count + rejected_count:
            raise RuntimeError(
                f"Reconciliation failed for {name}"
            )

        write_delta(rejected, quarantine)

        if valid_count == 0:
            raise RuntimeError(
                f"No valid records for {name}"
            )

        write_delta(valid, target)

        target_count = (
            spark.read.format("delta")
            .load(target.resolve().as_uri())
            .count()
        )

        if target_count != valid_count:
            raise RuntimeError(
                f"Target count mismatch for {name}"
            )

        quality = (
            valid_count / source_count * 100
            if source_count else 0
        )

        logger.info(
            "%s | Source: %d | Valid: %d | Rejected: %d",
            name,
            source_count,
            valid_count,
            rejected_count
        )

        logger.info(
            "%s | Data quality: %.2f%%",
            name,
            quality
        )

    finally:

        valid.unpersist()
        rejected.unpersist()


def run_silver_pipeline():

    spark = get_spark_session("DataNexus-Silver")

    try:

        logger.info("Silver pipeline started")

        for name, pipeline in PIPELINES.items():
            process_dataset(spark, name, pipeline)

        logger.info(
            "Silver pipeline completed successfully"
        )

    except Exception:

        logger.exception("Silver pipeline failed")
        raise

    finally:

        spark.stop()


if __name__ == "__main__":
    run_silver_pipeline()
