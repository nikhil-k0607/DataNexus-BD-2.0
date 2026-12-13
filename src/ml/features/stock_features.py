from pyspark.sql import functions as F
from pyspark.sql.window import Window

from config.settings import GOLD_DIR, DATA_DIR

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger


logger = get_logger("StockFeatureEngineering")

FEATURE_DIR = DATA_DIR / "features" / "stock_features"

FEATURE_COLUMNS = [
    "daily_return",
    "return_lag_1",
    "return_lag_2",
    "return_lag_5",
    "return_mean_5",
    "return_mean_20",
    "volatility_20",
    "sma_20_ratio",
    "sma_50_ratio",
    "rsi_14_simple",
    "volume_change",
    "momentum_5",
    "momentum_20",
]


def build_features(df):

    window = (
        Window.partitionBy("symbol")
        .orderBy("date")
    )

    w5 = window.rowsBetween(-4, 0)
    w20 = window.rowsBetween(-19, 0)

    df = (
        df
        .withColumn(
            "return_lag_1",
            F.lag("daily_return", 1).over(window)
        )
        .withColumn(
            "return_lag_2",
            F.lag("daily_return", 2).over(window)
        )
        .withColumn(
            "return_lag_5",
            F.lag("daily_return", 5).over(window)
        )
        .withColumn(
            "return_mean_5",
            F.avg("daily_return").over(w5)
        )
        .withColumn(
            "return_mean_20",
            F.avg("daily_return").over(w20)
        )
        .withColumn(
            "volatility_20",
            F.stddev("daily_return").over(w20)
        )
        .withColumn(
            "sma_20_ratio",
            F.try_divide("adjusted_close", "sma_20") - 1
        )
        .withColumn(
            "sma_50_ratio",
            F.try_divide("adjusted_close", "sma_50") - 1
        )
        .withColumn(
            "previous_volume",
            F.lag("volume").over(window)
        )
        .withColumn(
            "volume_change",
            F.try_divide("volume", "previous_volume") - 1
        )
        .withColumn(
            "momentum_5",
            F.try_divide(
                F.col("adjusted_close"),
                F.lag("adjusted_close", 5).over(window)
            ) - 1
        )
        .withColumn(
            "momentum_20",
            F.try_divide(
                F.col("adjusted_close"),
                F.lag("adjusted_close", 20).over(window)
            ) - 1
        )
        .withColumn(
            "target_return",
            F.lead("daily_return", 1).over(window)
        )
        .withColumn(
            "target_date",
            F.lead("date", 1).over(window)
        )
    )

    return df.select(
        "symbol",
        "date",
        "target_date",
        "adjusted_close",
        *FEATURE_COLUMNS,
        "target_return"
    ).dropna(
        subset=FEATURE_COLUMNS + ["target_return", "target_date"]
    )


def main():

    spark = get_spark_session("DataNexus-ML-Features")

    try:

        source = GOLD_DIR / "gold_stock_technical_indicators"

        df = (
            spark.read
            .format("delta")
            .load(source.resolve().as_uri())
        )

        source_count = df.count()

        features = build_features(df).persist()

        feature_count = features.count()

        if feature_count == 0:
            raise RuntimeError("No usable features generated")

        (
            features.write
            .format("delta")
            .mode("overwrite")
            .option("overwriteSchema", True)
            .save(FEATURE_DIR.resolve().as_uri())
        )

        logger.info("Source records: %d", source_count)
        logger.info("Feature records: %d", feature_count)
        logger.info("Total features: %d", len(FEATURE_COLUMNS))

        features.groupBy("symbol").count().show()

        features.select(
            "symbol",
            "date",
            "target_date",
            "daily_return",
            "volatility_20",
            "target_return"
        ).show(10)

        features.unpersist()

        logger.info("Feature engineering completed successfully")

    finally:

        spark.stop()


if __name__ == "__main__":
    main()
