from pyspark.sql import functions as F
from pyspark.sql.window import Window


def validate_stocks(df):

    valid = (
        F.col("symbol").isNotNull()
        & (F.length("symbol") > 0)
        & F.col("date").isNotNull()
        & (F.col("date") <= F.current_date())
        & (F.col("open") > 0)
        & (F.col("close") > 0)
        & (F.col("adjusted_close") > 0)
        & (F.col("low") > 0)
        & (F.col("high") >= F.col("low"))
        & (F.col("high") >= F.col("open"))
        & (F.col("high") >= F.col("close"))
        & (F.col("low") <= F.col("open"))
        & (F.col("low") <= F.col("close"))
        & (F.col("volume") >= 0)
    )

    return valid


def validate_energy(df):

    return (
        F.col("country").isNotNull()
        & (F.length("country") > 0)
        & F.col("country_code").rlike("^[A-Z]{3}$")
        & (F.col("year") >= 2016)
        & (F.col("year") <= F.year(F.current_date()))
        & F.col("technology").isNotNull()
        & (F.length("technology") > 0)
        & (F.col("generation_gwh") >= 0)
        & (~F.isnan("generation_gwh"))
        & (F.col("generation_gwh") < float("inf"))
    )


def validate_esg(df):

    return (
        F.col("symbol").isNotNull()
        & (F.length("symbol") > 0)
        & F.col("rating_date").isNotNull()
        & (F.col("rating_date") <= F.current_date())
        & (F.col("esg_risk_score") >= 0)
        & (~F.isnan("esg_risk_score"))
        & (F.col("esg_risk_score") < float("inf"))
    )


def apply_quality_rules(df, condition, keys):

    valid_condition = F.coalesce(
        condition,
        F.lit(False)
    )

    checked = df.withColumn(
        "_is_valid",
        valid_condition
    )

    invalid = (
        checked
        .filter(~F.col("_is_valid"))
        .withColumn(
            "_rejection_reason",
            F.lit("Data quality validation failed")
        )
    )

    candidates = checked.filter(F.col("_is_valid"))

    window = Window.partitionBy(*keys)

    candidates = candidates.withColumn(
        "_key_count",
        F.count(F.lit(1)).over(window)
    )

    duplicates = (
        candidates
        .filter(F.col("_key_count") > 1)
        .drop("_key_count")
        .withColumn(
            "_rejection_reason",
            F.lit("Duplicate business key")
        )
    )

    valid = (
        candidates
        .filter(F.col("_key_count") == 1)
        .drop("_key_count", "_is_valid")
    )

    rejected = (
        invalid
        .unionByName(duplicates)
        .drop("_is_valid")
    )

    return valid, rejected
