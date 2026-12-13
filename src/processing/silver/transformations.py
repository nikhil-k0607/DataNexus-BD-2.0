from pyspark.sql import functions as F


def transform_stocks(df):

    df = (
        df
        .withColumn("date", F.expr("try_cast(date AS DATE)"))
        .withColumn("symbol", F.upper(F.trim("symbol")))
        .withColumn("company", F.trim("company"))
        .withColumn("currency", F.upper(F.trim("currency")))
    )

    price_columns = [
        "open",
        "high",
        "low",
        "close",
        "adjusted_close",
    ]

    for column in price_columns:
        df = df.withColumn(
            column,
            F.expr(f"try_cast({column} AS DOUBLE)")
        )

    df = df.withColumn(
        "volume",
        F.expr("try_cast(volume AS BIGINT)")
    )

    return df


def transform_energy(df):

    return (
        df
        .withColumn("country", F.trim("country"))
        .withColumn(
            "country_code",
            F.upper(F.trim("country_code"))
        )
        .withColumn(
            "year",
            F.expr("try_cast(year AS INT)")
        )
        .withColumn(
            "technology",
            F.trim("technology")
        )
        .withColumn(
            "generation_gwh",
            F.expr(
                "try_cast(generation_gwh AS DOUBLE)"
            )
        )
    )


def transform_esg(df):

    df = (
        df
        .withColumn("symbol", F.upper(F.trim("symbol")))
        .withColumn("company", F.trim("company"))
        .withColumn(
            "rating_date",
            F.expr("try_cast(rating_date AS DATE)")
        )
        .withColumn("year", F.year("rating_date"))
    )

    score_columns = [
        "environmental_risk_score",
        "social_risk_score",
        "governance_risk_score",
        "esg_risk_score",
    ]

    for column in score_columns:
        df = df.withColumn(
            column,
            F.expr(f"try_cast({column} AS DOUBLE)")
        )

    return df
