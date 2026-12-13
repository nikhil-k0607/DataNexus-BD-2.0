from config.settings import GOLD_DIR, DATA_DIR
from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger

logger = get_logger("APIExport")

SERVING_DIR = DATA_DIR / "serving"

TABLES = {
    "stocks": "gold_stock_daily_returns",
    "indicators": "gold_stock_technical_indicators",
    "risk": "gold_stock_risk_metrics",
    "energy": "gold_energy_country_summary",
    "energy_growth": "gold_energy_growth",
    "energy_technology": "gold_energy_technology_summary",
    "esg": "gold_esg_company_ranking",
    "esg_sectors": "gold_esg_sector_summary",
    "stock_predictions": "gold_stock_predictions",
    "stock_model_metrics": "gold_ml_model_metrics",
    "energy_predictions": "gold_energy_predictions",
    "energy_model_metrics": "gold_energy_model_metrics",
    "anomalies": "gold_stock_anomalies",
    "anomaly_summary": "gold_anomaly_summary",
}


def main():

    SERVING_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    spark = get_spark_session(
        "DataNexus-API-Export"
    )

    try:

        for name, table in TABLES.items():

            source = GOLD_DIR / table

            df = (
                spark.read
                .format("delta")
                .load(source.resolve().as_uri())
                .toPandas()
            )

            target = SERVING_DIR / f"{name}.json"
            temporary = SERVING_DIR / f"{name}.tmp"

            df.to_json(
                temporary,
                orient="records",
                date_format="iso",
                indent=2
            )

            temporary.replace(target)

            logger.info(
                "Exported %s | Records: %d",
                name,
                len(df)
            )

        logger.info(
            "API export completed successfully"
        )

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
