import pytest

from pyspark.sql import functions as F

from config.settings import GOLD_DIR


pytestmark = pytest.mark.data_quality


def read_gold(spark, name):

    return (
        spark.read
        .format("delta")
        .load((GOLD_DIR / name).resolve().as_uri())
    )


@pytest.fixture(scope="module")
def stock_returns(spark):

    return read_gold(
        spark,
        "gold_stock_daily_returns"
    )


@pytest.fixture(scope="module")
def technical_indicators(spark):

    return read_gold(
        spark,
        "gold_stock_technical_indicators"
    )


@pytest.fixture(scope="module")
def energy_growth(spark):

    return read_gold(
        spark,
        "gold_energy_growth"
    )


@pytest.fixture(scope="module")
def esg_ranking(spark):

    return read_gold(
        spark,
        "gold_esg_company_ranking"
    )


def test_daily_return_calculation(stock_returns):

    comparable = stock_returns.filter(
        F.col("previous_close").isNotNull() &
        (F.col("previous_close") > 0)
    )

    expected = (
        F.col("adjusted_close") /
        F.col("previous_close")
    ) - 1

    invalid = comparable.filter(
        F.col("daily_return").isNull() |
        (
            F.abs(F.col("daily_return") - expected)
            > 0.0001
        )
    )

    assert comparable.count() > 0
    assert invalid.count() == 0


def test_daily_return_percentage(stock_returns):

    invalid = stock_returns.filter(
        F.col("daily_return").isNotNull() &
        (
            F.col("daily_return_pct").isNull() |
            (
                F.abs(
                    F.col("daily_return_pct") -
                    F.col("daily_return") * 100
                ) > 0.001
            )
        )
    )

    assert invalid.count() == 0


def test_rsi_range(technical_indicators):

    invalid = technical_indicators.filter(
        F.col("rsi_14_simple").isNotNull() &
        (
            (F.col("rsi_14_simple") < 0) |
            (F.col("rsi_14_simple") > 100)
        )
    )

    assert invalid.count() == 0


@pytest.mark.parametrize(
    "column",
    ["sma_20", "sma_50", "sma_200"]
)
def test_positive_moving_averages(
    technical_indicators,
    column
):

    assert technical_indicators.filter(
        F.col(column).isNotNull() &
        (F.col(column) <= 0)
    ).count() == 0


def test_energy_growth_calculation(energy_growth):

    comparable = energy_growth.filter(
        (F.col("previous_generation_gwh") > 0) &
        (
            F.col("year") -
            F.col("previous_year") == 1
        )
    )

    expected = (
        (
            F.col("generation_gwh") -
            F.col("previous_generation_gwh")
        ) /
        F.col("previous_generation_gwh")
    ) * 100

    invalid = comparable.filter(
        F.col("yoy_growth_pct").isNull() |
        (
            F.abs(
                F.col("yoy_growth_pct") - expected
            ) > 0.01
        )
    )

    assert comparable.count() > 0
    assert invalid.count() == 0


def test_no_growth_across_missing_years(energy_growth):

    invalid = energy_growth.filter(
        (F.col("year") - F.col("previous_year") != 1) &
        F.col("yoy_growth_pct").isNotNull()
    )

    assert invalid.count() == 0


def test_esg_risk_classification(esg_ranking):

    score = F.col("esg_risk_score")

    expected = (
        F.when(score < 10, "Negligible")
        .when(score < 20, "Low")
        .when(score < 30, "Medium")
        .when(score < 40, "High")
        .otherwise("Severe")
    )

    invalid = esg_ranking.filter(
        F.col("risk_category").isNull() |
        (F.col("risk_category") != expected)
    )

    assert invalid.count() == 0


def test_country_generation_aggregation(spark):

    country_summary = read_gold(
        spark,
        "gold_energy_country_summary"
    )

    assert country_summary.count() > 0

    assert country_summary.filter(
        F.col("total_generation_gwh") < 0
    ).count() == 0


def test_country_rank_positive(spark):

    summary = read_gold(
        spark,
        "gold_energy_country_summary"
    )

    assert summary.filter(
        F.col("country_rank").isNull() |
        (F.col("country_rank") < 1)
    ).count() == 0
