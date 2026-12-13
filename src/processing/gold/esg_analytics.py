from pyspark.sql import functions as F
from pyspark.sql.window import Window


def classify_risk(df):

    score = F.col("esg_risk_score")

    return df.withColumn(
        "risk_category",
        F.when(score < 10, "Negligible")
        .when(score < 20, "Low")
        .when(score < 30, "Medium")
        .when(score < 40, "High")
        .otherwise("Severe")
    )


def sector_summary(df):

    df = classify_risk(df)

    return (
        df
        .groupBy("sector", "year")
        .agg(
            F.countDistinct("symbol")
            .alias("company_count"),

            F.avg("esg_risk_score")
            .alias("avg_esg_risk"),

            F.avg("environmental_risk_score")
            .alias("avg_environmental_risk"),

            F.avg("social_risk_score")
            .alias("avg_social_risk"),

            F.avg("governance_risk_score")
            .alias("avg_governance_risk"),

            F.min("esg_risk_score")
            .alias("min_esg_risk"),

            F.max("esg_risk_score")
            .alias("max_esg_risk")
        )
    )


def company_ranking(df):

    window = (
        Window.partitionBy("year")
        .orderBy(F.asc("esg_risk_score"))
    )

    sector_window = (
        Window.partitionBy("sector", "year")
        .orderBy(F.asc("esg_risk_score"))
    )

    return (
        classify_risk(df)
        .withColumn(
            "overall_risk_rank",
            F.dense_rank().over(window)
        )
        .withColumn(
            "sector_risk_rank",
            F.dense_rank().over(sector_window)
        )
    )
