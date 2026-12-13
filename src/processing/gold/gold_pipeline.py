from config.settings import SILVER_DIR, GOLD_DIR

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger

from src.processing.gold.stock_analytics import (
    daily_returns,
    technical_indicators,
    risk_metrics,
)

from src.processing.gold.energy_analytics import (
    country_summary,
    energy_growth,
    technology_summary,
)

from src.processing.gold.esg_analytics import (
    sector_summary,
    company_ranking,
)

logger = get_logger("GoldPipeline")


def read_silver(spark, name):

    path = SILVER_DIR / f"silver_{name}"

    return (
        spark.read
        .format("delta")
        .load(path.resolve().as_uri())
    )


def write_gold(spark, df, name):

    path = GOLD_DIR / name

    logger.info("Writing Gold table: %s", name)

    (
        df.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", True)
        .save(path.resolve().as_uri())
    )

    records = (
        spark.read
        .format("delta")
        .load(path.resolve().as_uri())
        .count()
    )

    if records == 0:
        raise RuntimeError(f"Empty Gold table: {name}")

    logger.info(
        "%s | Records: %d",
        name,
        records
    )

    return records


def run_gold_pipeline():

    spark = get_spark_session("DataNexus-Gold")

    try:

        logger.info("Gold pipeline started")

        stocks = read_silver(spark, "stocks")
        energy = read_silver(spark, "renewable_energy")
        esg = read_silver(spark, "esg")

        returns = daily_returns(stocks).persist()

        tables = {
            "gold_stock_daily_returns":
                returns,

            "gold_stock_technical_indicators":
                technical_indicators(returns),

            "gold_stock_risk_metrics":
                risk_metrics(returns),

            "gold_energy_country_summary":
                country_summary(energy),

            "gold_energy_growth":
                energy_growth(energy),

            "gold_energy_technology_summary":
                technology_summary(energy),

            "gold_esg_sector_summary":
                sector_summary(esg),

            "gold_esg_company_ranking":
                company_ranking(esg),
        }

        for name, df in tables.items():

            write_gold(spark, df, name)

        returns.unpersist()

        logger.info(
            "Gold pipeline completed successfully"
        )

        logger.info(
            "Total Gold tables: %d",
            len(tables)
        )

    except Exception:

        logger.exception("Gold pipeline failed")
        raise

    finally:

        spark.stop()


if __name__ == "__main__":
    run_gold_pipeline()
