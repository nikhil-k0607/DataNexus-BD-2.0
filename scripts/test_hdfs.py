from config.settings import (
    HDFS_RAW_DIR,
    HDFS_BRONZE_DIR,
)

from src.utils.spark_session import get_spark_session

spark = get_spark_session("DataNexus-HDFS-Test")

try:
    source = f"{HDFS_RAW_DIR}/stocks.csv"
    target = f"{HDFS_BRONZE_DIR}/stock_test"

    print("Reading data from:", source)

    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", False)
        .csv(source)
    )

    source_count = df.count()

    assert source_count > 0, "Empty source dataset"

    print("Source records:", source_count)

    df.select(
        "date", "symbol", "close"
    ).show(5)

    print("Writing Delta table to HDFS")

    (
        df.write
        .format("delta")
        .mode("overwrite")
        .save(target)
    )

    result = (
        spark.read
        .format("delta")
        .load(target)
    )

    target_count = result.count()

    assert source_count == target_count

    print("Target records:", target_count)
    print("HDFS read successful!")
    print("HDFS Delta write successful!")
    print("Record reconciliation successful!")
    print("HDFS integration test passed!")

finally:
    spark.stop()
