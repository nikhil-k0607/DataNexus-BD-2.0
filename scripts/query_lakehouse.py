from config.settings import GOLD_DIR
from src.utils.spark_session import get_spark_session

spark = get_spark_session("DataNexus-SQL-Analytics")

try:

    tables = [
        "gold_stock_daily_returns",
        "gold_stock_technical_indicators",
        "gold_stock_risk_metrics",
        "gold_energy_country_summary",
        "gold_energy_growth",
        "gold_energy_technology_summary",
        "gold_esg_sector_summary",
        "gold_esg_company_ranking",
    ]

    print("\n===== GOLD TABLE INVENTORY =====")

    for table in tables:

        path = GOLD_DIR / table

        df = (
            spark.read
            .format("delta")
            .load(path.resolve().as_uri())
        )

        df.createOrReplaceTempView(table)

        print(f"{table}: {df.count()} records")

    print("\n===== STOCK RISK ANALYSIS =====")

    spark.sql("""
        SELECT
            symbol,
            company,
            ROUND(annualized_return * 100, 2)
                AS annual_return_pct,
            ROUND(annualized_volatility * 100, 2)
                AS volatility_pct,
            ROUND(sharpe_ratio, 2) AS sharpe_ratio
        FROM gold_stock_risk_metrics
        ORDER BY sharpe_ratio DESC
    """).show(truncate=False)

    print("\n===== TOP RENEWABLE ENERGY COUNTRIES =====")

    spark.sql("""
        SELECT
            country,
            year,
            ROUND(total_generation_gwh, 2)
                AS generation_gwh,
            country_rank
        FROM gold_energy_country_summary
        WHERE year = (
            SELECT MAX(year)
            FROM gold_energy_country_summary
        )
        ORDER BY country_rank
        LIMIT 10
    """).show(truncate=False)

    print("\n===== RENEWABLE TECHNOLOGY SHARE =====")

    spark.sql("""
        SELECT
            year,
            technology,
            ROUND(total_generation_gwh, 2)
                AS generation_gwh,
            ROUND(technology_share_pct, 2)
                AS share_pct
        FROM gold_energy_technology_summary
        WHERE year = (
            SELECT MAX(year)
            FROM gold_energy_technology_summary
        )
        ORDER BY share_pct DESC
    """).show(truncate=False)

    print("\n===== ESG SECTOR RISK =====")

    spark.sql("""
        SELECT
            sector,
            year,
            company_count,
            ROUND(avg_esg_risk, 2)
                AS average_risk
        FROM gold_esg_sector_summary
        ORDER BY average_risk ASC
    """).show(truncate=False)

    print("\n===== ESG RISK DISTRIBUTION =====")

    spark.sql("""
        SELECT
            risk_category,
            COUNT(*) AS company_count
        FROM gold_esg_company_ranking
        GROUP BY risk_category
        ORDER BY company_count DESC
    """).show(truncate=False)

    print("\nLakehouse verification completed!")

finally:

    spark.stop()
