from pathlib import Path

from pyspark.sql import SparkSession
from delta import configure_spark_with_delta_pip

builder = (
    SparkSession.builder
    .appName("DataNexus-Delta-Test")
    .master("local[4]")
    .config("spark.driver.memory", "2g")
    .config("spark.sql.shuffle.partitions", "8")
    .config("spark.hadoop.fs.defaultFS", "file:///")
    .config(
        "spark.sql.extensions",
        "io.delta.sql.DeltaSparkSessionExtension"
    )
    .config(
        "spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
)

spark = configure_spark_with_delta_pip(builder).getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

try:
    print("Spark Version:", spark.version)

    data = [
        ("NVDA", 150.50),
        ("AMD", 125.75),
        ("INTC", 35.20),
        ("TSM", 180.40),
    ]

    df = spark.createDataFrame(
        data, ["symbol", "price"]
    )

    path = Path("data/bronze/delta_test").resolve().as_uri()

    print("Storage Path:", path)

    # Write Delta table
    df.write.format("delta").mode("overwrite").save(path)

    print("Delta Lake write successful!")

    # Read Delta table
    result = spark.read.format("delta").load(path)

    result.show()

    assert result.count() == 4

    print("Delta Lake read successful!")
    print("Delta Lake test passed!")

finally:
    spark.stop()
