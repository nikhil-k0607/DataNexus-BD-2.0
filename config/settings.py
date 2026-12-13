from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"

RAW_DIR = DATA_DIR / "raw"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"
QUARANTINE_DIR = DATA_DIR / "quarantine"

LOG_DIR = PROJECT_ROOT / "logs"

APP_NAME = "DataNexus-BD"

SPARK_MASTER = "local[4]"
SPARK_DRIVER_MEMORY = "2g"
SPARK_SHUFFLE_PARTITIONS = "8"

DATASETS = {
    "stocks": {
        "filename": "stocks.csv",
        "bronze_table": "bronze_stocks",
    },
    "renewable_energy": {
        "filename": "renewable_energy.csv",
        "bronze_table": "bronze_renewable_energy",
    },
    "esg": {
        "filename": "esg.csv",
        "bronze_table": "bronze_esg",
    },
}
