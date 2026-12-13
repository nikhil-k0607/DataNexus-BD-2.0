import pytest

from pyspark.sql import functions as F

from config.settings import SILVER_DIR


pytestmark = pytest.mark.data_quality


def read_silver(spark, required_columns):

    matches = []

    for path in SILVER_DIR.iterdir():

        if not (path / "_delta_log").is_dir():
            continue

        df = (
            spark.read
            .format("delta")
            .load(path.resolve().as_uri())
        )

        if required_columns.issubset(set(df.columns)):
            matches.append(df)

    assert len(matches) == 1, (
        f"Expected exactly one matching Silver table "
        f"for {required_columns}, found {len(matches)}"
    )

    return matches[0]


@pytest.fixture(scope="module")
def stocks(spark):

    return read_silver(
        spark,
        {"symbol", "date", "adjusted_close", "volume"}
    )


@pytest.fixture(scope="module")
def energy(spark):

    return read_silver(
        spark,
        {"country", "year", "technology", "generation_gwh"}
    )


@pytest.fixture(scope="module")
def esg(spark):

    return read_silver(
        spark,
        {"symbol", "esg_risk_score", "rating_date"}
    )


def assert_unique(df, keys):

    duplicates = (
        df.groupBy(*keys)
        .count()
        .filter(F.col("count") > 1)
        .count()
    )

    assert duplicates == 0


def assert_no_nulls(df, columns):

    for column in columns:

        assert df.filter(
            F.col(column).isNull()
        ).count() == 0, f"Null values in {column}"


def test_stock_records_available(stocks):

    assert stocks.count() > 0


def test_stock_unique_business_key(stocks):

    assert_unique(stocks, ["symbol", "date"])


def test_stock_required_values(stocks):

    assert_no_nulls(
        stocks,
        ["symbol", "date", "adjusted_close"]
    )


def test_positive_adjusted_prices(stocks):

    assert stocks.filter(
        F.col("adjusted_close") <= 0
    ).count() == 0


def test_non_negative_volume(stocks):

    assert stocks.filter(
        F.col("volume") < 0
    ).count() == 0


def test_valid_ohlc_range(stocks):

    invalid = stocks.filter(
        (F.col("high") < F.col("low")) |
        (F.col("high") < F.col("open")) |
        (F.col("high") < F.col("close")) |
        (F.col("low") > F.col("open")) |
        (F.col("low") > F.col("close"))
    )

    assert invalid.count() == 0


def test_energy_records_available(energy):

    assert energy.count() > 0


def test_energy_unique_business_key(energy):

    assert_unique(
        energy,
        ["country", "year", "technology"]
    )


def test_energy_required_values(energy):

    assert_no_nulls(
        energy,
        [
            "country",
            "year",
            "technology",
            "generation_gwh"
        ]
    )


def test_energy_non_negative_generation(energy):

    assert energy.filter(
        F.col("generation_gwh") < 0
    ).count() == 0


def test_valid_energy_year(energy):

    assert energy.filter(
        (F.col("year") < 1900) |
        (F.col("year") > F.year(F.current_date()))
    ).count() == 0


def test_esg_records_available(esg):

    assert esg.count() > 0


def test_esg_unique_business_key(esg):

    assert_unique(esg, ["symbol", "rating_date"])


def test_esg_required_values(esg):

    assert_no_nulls(
        esg,
        ["symbol", "rating_date", "esg_risk_score"]
    )


def test_non_negative_esg_risk(esg):

    assert esg.filter(
        F.col("esg_risk_score") < 0
    ).count() == 0
