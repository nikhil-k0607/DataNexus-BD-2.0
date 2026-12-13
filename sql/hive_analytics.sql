USE datanexus;

-- Verify table counts

SELECT COUNT(*) AS stock_records
FROM stock_risk_metrics;

SELECT COUNT(*) AS energy_records
FROM energy_country_summary;

SELECT COUNT(*) AS esg_records
FROM esg_sector_summary;


-- Semiconductor financial performance

SELECT
    symbol,
    company,
    ROUND(annualized_return * 100, 2) AS annual_return_pct,
    ROUND(annualized_volatility * 100, 2) AS volatility_pct,
    ROUND(sharpe_ratio, 2) AS sharpe_ratio
FROM stock_risk_metrics
ORDER BY sharpe_ratio DESC;


-- Renewable energy country rankings

SELECT
    country,
    year,
    ROUND(total_generation_gwh, 2) AS generation_gwh,
    country_rank
FROM energy_country_summary
WHERE year = (
    SELECT MAX(year)
    FROM energy_country_summary
)
ORDER BY country_rank
LIMIT 10;


-- Sector-level ESG risk

SELECT
    sector,
    year,
    company_count,
    ROUND(avg_esg_risk, 2) AS average_risk
FROM esg_sector_summary
ORDER BY average_risk ASC;
