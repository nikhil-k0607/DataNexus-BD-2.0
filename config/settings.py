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


# Kafka configuration

import os

KAFKA_BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

KAFKA_TOPICS = {
    "stocks": "datanexus.stocks",
    "renewable_energy": "datanexus.energy",
    "esg": "datanexus.esg",
}

CHECKPOINT_DIR = DATA_DIR / "checkpoints"

STREAMING_BRONZE_DIR = BRONZE_DIR / "streaming"


# HDFS configuration

HDFS_URI = os.getenv(
    "HDFS_URI",
    "hdfs://localhost:9000"
)

HDFS_ROOT = f"{HDFS_URI}/user/nik/datanexus"

HDFS_RAW_DIR = f"{HDFS_ROOT}/raw"
HDFS_BRONZE_DIR = f"{HDFS_ROOT}/bronze"
HDFS_SILVER_DIR = f"{HDFS_ROOT}/silver"
HDFS_GOLD_DIR = f"{HDFS_ROOT}/gold"
HDFS_QUARANTINE_DIR = f"{HDFS_ROOT}/quarantine"
