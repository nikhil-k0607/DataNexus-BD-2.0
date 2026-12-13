CREATE DATABASE IF NOT EXISTS datanexus;

USE datanexus;

CREATE EXTERNAL TABLE IF NOT EXISTS stock_risk_metrics (
    symbol STRING,
    company STRING,
    observations BIGINT,
    start_date DATE,
    end_date DATE,
    avg_daily_return DOUBLE,
    daily_volatility DOUBLE,
    worst_daily_return DOUBLE,
    best_daily_return DOUBLE,
    annualized_return DOUBLE,
    annualized_volatility DOUBLE,
    sharpe_ratio DOUBLE
)
STORED AS PARQUET
LOCATION 'hdfs://localhost:9000/user/nik/datanexus/warehouse/stock_risk_metrics';


CREATE EXTERNAL TABLE IF NOT EXISTS energy_country_summary (
    country STRING,
    country_code STRING,
    year INT,
    total_generation_gwh DOUBLE,
    technology_count BIGINT,
    country_rank INT
)
STORED AS PARQUET
LOCATION 'hdfs://localhost:9000/user/nik/datanexus/warehouse/energy_country_summary';


CREATE EXTERNAL TABLE IF NOT EXISTS esg_sector_summary (
    sector STRING,
    year INT,
    company_count BIGINT,
    avg_esg_risk DOUBLE,
    avg_environmental_risk DOUBLE,
    avg_social_risk DOUBLE,
    avg_governance_risk DOUBLE,
    min_esg_risk DOUBLE,
    max_esg_risk DOUBLE
)
STORED AS PARQUET
LOCATION 'hdfs://localhost:9000/user/nik/datanexus/warehouse/esg_sector_summary';

SHOW TABLES;
