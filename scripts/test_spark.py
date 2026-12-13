import sys
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("DataNexus-Spark-Test")
    .master("local[4]")
    .config("spark.driver.memory", "2g")
    .config("spark.sql.shuffle.partitions", "8")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

print("Python Version:", sys.version)
print("Spark Version:", spark.version)

data = [
    ("NVDA", 150.50),
    ("AMD", 125.75),
    ("INTC", 35.20),
    ("TSM", 180.40),
]

df = spark.createDataFrame(
    data, ["company", "stock_price"]
)

df.show()

assert df.count() == 4

print("Spark test successful!")

spark.stop()
