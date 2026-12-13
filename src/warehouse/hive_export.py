from config.settings import GOLD_DIR, HDFS_ROOT
from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger

logger = get_logger("HiveExport")

TABLES = {
    "gold_stock_risk_metrics": "stock_risk_metrics",
    "gold_energy_country_summary": "energy_country_summary",
    "gold_esg_sector_summary": "esg_sector_summary",
}


def main():

    spark = get_spark_session("DataNexus-Hive-Export")

    try:

        for source_table, target_table in TABLES.items():

            source = GOLD_DIR / source_table

            target = (
                f"{HDFS_ROOT}/warehouse/{target_table}"
            )

            df = (
                spark.read
                .format("delta")
                .load(source.resolve().as_uri())
            )

            source_count = df.count()

            (
                df.write
                .mode("overwrite")
                .parquet(target)
            )

            target_count = (
                spark.read.parquet(target).count()
            )

            if source_count != target_count:
                raise RuntimeError(
                    f"Reconciliation failed: {target_table}"
                )

            logger.info(
                "%s | Exported records: %d",
                target_table,
                target_count
            )

            print("\nTable:", target_table)
            print("Location:", target)

            df.printSchema()

        logger.info("Hive export completed successfully")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
