from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip

from config.settings import (
    APP_NAME,
    SPARK_MASTER,
    SPARK_DRIVER_MEMORY,
    SPARK_SHUFFLE_PARTITIONS,
)


def get_spark_session(app_name=APP_NAME, enable_kafka=False):

    builder = (
        SparkSession.builder
        .appName(app_name)
        .master(SPARK_MASTER)
        .config(
            "spark.driver.memory",
            SPARK_DRIVER_MEMORY
        )
        .config(
            "spark.sql.shuffle.partitions",
            SPARK_SHUFFLE_PARTITIONS
        )
        .config("spark.hadoop.fs.defaultFS", "file:///")
        .config("spark.sql.session.timeZone", "UTC")
        .config(
            "spark.sql.extensions",
            "io.delta.sql.DeltaSparkSessionExtension"
        )
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog"
        )
    )

    packages = []

    if enable_kafka:
        packages.append(
            "org.apache.spark:spark-sql-kafka-0-10_2.13:4.0.2"
        )

    spark = configure_spark_with_delta_pip(
        builder,
        extra_packages=packages
    ).getOrCreate()

    spark.sparkContext.setLogLevel("WARN")

    return spark
