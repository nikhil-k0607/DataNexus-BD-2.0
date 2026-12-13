import argparse

from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
    BooleanType,
)

from config.settings import (
    KAFKA_BOOTSTRAP_SERVERS,
    KAFKA_TOPICS,
    CHECKPOINT_DIR,
    STREAMING_BRONZE_DIR,
)

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger


logger = get_logger("KafkaStreamingConsumer")


EVENT_SCHEMA = StructType([
    StructField("event_id", StringType(), True),
    StructField("event_type", StringType(), True),
    StructField("event_timestamp", StringType(), True),
    StructField("schema_version", IntegerType(), True),
    StructField("dataset", StringType(), True),
    StructField("is_replay", BooleanType(), True),
])


def consume_dataset(spark, dataset, continuous=False):

    topic = KAFKA_TOPICS[dataset]

    target_path = (
        STREAMING_BRONZE_DIR / f"stream_{dataset}"
    )

    checkpoint_path = CHECKPOINT_DIR / dataset

    logger.info("Subscribing to topic: %s", topic)

    kafka_stream = (
        spark.readStream
        .format("kafka")
        .option(
            "kafka.bootstrap.servers",
            KAFKA_BOOTSTRAP_SERVERS
        )
        .option("subscribe", topic)
        .option("startingOffsets", "earliest")
        .option("maxOffsetsPerTrigger", 5000)
        .option("failOnDataLoss", "true")
        .load()
    )

    raw = kafka_stream.select(
        F.col("key").cast("string").alias("message_key"),
        F.col("value").cast("string").alias("raw_message"),
        F.col("topic"),
        F.col("partition"),
        F.col("offset"),
        F.col("timestamp").alias("kafka_timestamp"),
    )

    parsed = raw.withColumn(
        "event",
        F.from_json("raw_message", EVENT_SCHEMA)
    )

    result = parsed.select(
        "*",
        "event.*",
        F.get_json_object(
            "raw_message", "$.payload"
        ).alias("payload_json")
    ).drop("event")

    result = (
        result
        .withColumn(
            "_ingestion_timestamp",
            F.current_timestamp()
        )
        .withColumn(
            "_expected_dataset",
            F.lit(dataset)
        )
    )

    valid = (
        F.col("event_id").rlike("^[a-f0-9]{64}$")
        & (F.col("dataset") == F.lit(dataset))
        & (F.col("schema_version") == 1)
        & F.col("payload_json").isNotNull()
    )

    result = result.withColumn(
        "_is_valid_event",
        F.coalesce(valid, F.lit(False))
    )

    writer = (
        result.writeStream
        .format("delta")
        .outputMode("append")
        .queryName(f"datanexus_{dataset}")
        .option(
            "checkpointLocation",
            checkpoint_path.resolve().as_uri()
        )
        .option(
            "path",
            target_path.resolve().as_uri()
        )
    )

    if continuous:
        writer = writer.trigger(processingTime="10 seconds")
    else:
        writer = writer.trigger(availableNow=True)

    query = writer.start()

    logger.info("Streaming query started: %s", dataset)

    query.awaitTermination()

    logger.info("Streaming query completed: %s", dataset)

    df = (
        spark.read
        .format("delta")
        .load(target_path.resolve().as_uri())
    )

    df.agg(
        F.count("*").alias("total_events"),
        F.countDistinct("event_id").alias("unique_event_ids"),
        F.count(
            F.when(~F.col("_is_valid_event"), 1)
        ).alias("invalid_events")
    ).show()

    logger.info(
        "Delta table: %s",
        target_path
    )


def main():

    parser = argparse.ArgumentParser(
        description="DataNexus Spark Streaming Consumer"
    )

    parser.add_argument(
        "--dataset",
        choices=["all", *KAFKA_TOPICS.keys()],
        default="stocks"
    )

    parser.add_argument(
        "--continuous",
        action="store_true"
    )

    args = parser.parse_args()

    if args.continuous and args.dataset == "all":
        parser.error(
            "Select one dataset for continuous mode"
        )

    spark = get_spark_session(
        "DataNexus-Streaming",
        enable_kafka=True
    )

    datasets = (
        list(KAFKA_TOPICS.keys())
        if args.dataset == "all"
        else [args.dataset]
    )

    try:

        for dataset in datasets:
            consume_dataset(
                spark,
                dataset,
                continuous=args.continuous
            )

    except KeyboardInterrupt:
        logger.info("Stopping streaming consumer")

    except Exception:
        logger.exception("Streaming consumer failed")
        raise

    finally:

        for query in spark.streams.active:
            query.stop()

        spark.stop()


if __name__ == "__main__":
    main()
