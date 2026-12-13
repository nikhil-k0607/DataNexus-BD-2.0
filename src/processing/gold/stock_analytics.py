from pyspark.sql import functions as F
from pyspark.sql.window import Window


def daily_returns(df):

    window = (
        Window.partitionBy("symbol")
        .orderBy("date")
    )

    return (
        df
        .withColumn(
            "previous_close",
            F.lag("adjusted_close").over(window)
        )
        .withColumn(
            "daily_return",
            F.try_divide(
                F.col("adjusted_close"),
                F.col("previous_close")
            ) - 1
        )
        .withColumn(
            "daily_return_pct",
            F.col("daily_return") * 100
        )
    )


def technical_indicators(df):

    base = (
        Window.partitionBy("symbol")
        .orderBy("date")
    )

    w20 = base.rowsBetween(-19, 0)
    w50 = base.rowsBetween(-49, 0)
    w200 = base.rowsBetween(-199, 0)
    w14 = base.rowsBetween(-13, 0)

    df = (
        df
        .withColumn(
            "sma_20",
            F.when(
                F.count("adjusted_close").over(w20) == 20,
                F.avg("adjusted_close").over(w20)
            )
        )
        .withColumn(
            "sma_50",
            F.when(
                F.count("adjusted_close").over(w50) == 50,
                F.avg("adjusted_close").over(w50)
            )
        )
        .withColumn(
            "sma_200",
            F.when(
                F.count("adjusted_close").over(w200) == 200,
                F.avg("adjusted_close").over(w200)
            )
        )
        .withColumn(
            "price_change",
            F.col("adjusted_close")
            - F.col("previous_close")
        )
        .withColumn(
            "gain",
            F.when(
                F.col("price_change").isNotNull(),
                F.greatest(F.col("price_change"), F.lit(0.0))
            )
        )
        .withColumn(
            "loss",
            F.when(
                F.col("price_change").isNotNull(),
                F.greatest(-F.col("price_change"), F.lit(0.0))
            )
        )
        .withColumn(
            "avg_gain",
            F.avg("gain").over(w14)
        )
        .withColumn(
            "avg_loss",
            F.avg("loss").over(w14)
        )
        .withColumn(
            "rsi_14_simple",
            F.when(
                F.count("price_change").over(w14) < 14,
                F.lit(None).cast("double")
            )
            .when(
                (F.col("avg_gain") == 0)
                & (F.col("avg_loss") == 0),
                50.0
            )
            .when(F.col("avg_loss") == 0, 100.0)
            .otherwise(
                100 - 100 / (
                    1 + F.try_divide(
                        F.col("avg_gain"),
                        F.col("avg_loss")
                    )
                )
            )
        )
    )

    return df.drop(
        "gain", "loss", "avg_gain", "avg_loss"
    )


def risk_metrics(df):

    trading_days = 252
    risk_free_rate = 0.0

    return (
        df
        .filter(F.col("daily_return").isNotNull())
        .groupBy("symbol", "company")
        .agg(
            F.count("*").alias("observations"),
            F.min("date").alias("start_date"),
            F.max("date").alias("end_date"),
            F.avg("daily_return").alias("avg_daily_return"),
            F.stddev("daily_return").alias("daily_volatility"),
            F.min("daily_return").alias("worst_daily_return"),
            F.max("daily_return").alias("best_daily_return")
        )
        .withColumn(
            "annualized_return",
            F.col("avg_daily_return") * trading_days
        )
        .withColumn(
            "annualized_volatility",
            F.col("daily_volatility") * F.sqrt(
                F.lit(trading_days)
            )
        )
        .withColumn(
            "sharpe_ratio",
            F.try_divide(
                F.col("annualized_return") - risk_free_rate,
                F.col("annualized_volatility")
            )
        )
    )
