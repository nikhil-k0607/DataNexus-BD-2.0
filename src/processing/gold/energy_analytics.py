from pyspark.sql import functions as F
from pyspark.sql.window import Window


def country_summary(df):

    window = (
        Window.partitionBy("year")
        .orderBy(F.desc("total_generation_gwh"))
    )

    return (
        df
        .groupBy("country", "country_code", "year")
        .agg(
            F.sum("generation_gwh")
            .alias("total_generation_gwh"),

            F.countDistinct("technology")
            .alias("technology_count")
        )
        .withColumn(
            "country_rank",
            F.dense_rank().over(window)
        )
    )


def energy_growth(df):

    window = (
        Window.partitionBy(
            "country_code", "technology"
        )
        .orderBy("year")
    )

    return (
        df
        .withColumn(
            "previous_year",
            F.lag("year").over(window)
        )
        .withColumn(
            "previous_generation_gwh",
            F.lag("generation_gwh").over(window)
        )
        .withColumn(
            "yoy_growth_pct",
            F.when(
                F.col("year") - F.col("previous_year") == 1,
                F.try_divide(
                    F.col("generation_gwh")
                    - F.col("previous_generation_gwh"),
                    F.col("previous_generation_gwh")
                ) * 100
            )
        )
    )


def technology_summary(df):

    window = Window.partitionBy("year")

    return (
        df
        .groupBy("year", "technology")
        .agg(
            F.sum("generation_gwh")
            .alias("total_generation_gwh"),

            F.countDistinct("country_code")
            .alias("reporting_countries")
        )
        .withColumn(
            "total_reported_generation_gwh",
            F.sum("total_generation_gwh").over(window)
        )
        .withColumn(
            "technology_share_pct",
            F.try_divide(
                F.col("total_generation_gwh"),
                F.col("total_reported_generation_gwh")
            ) * 100
        )
    )
