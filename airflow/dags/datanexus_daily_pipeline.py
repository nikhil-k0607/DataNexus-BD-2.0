from datetime import timedelta

import pendulum

from airflow.sdk import DAG
from airflow.providers.ssh.operators.ssh import SSHOperator


PROJECT_DIR = "/home/nik/Projects/DataNexus-BD"

PYTHON = f"{PROJECT_DIR}/.venv/bin/python"

SSH_CONNECTION = "datanexus_host"

DEFAULT_ARGS = {
    "owner": "datanexus",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}


def pipeline_task(task_id, module):

    return SSHOperator(
        task_id=task_id,
        ssh_conn_id=SSH_CONNECTION,
        command=(
            f"cd {PROJECT_DIR} && "
            f"export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 && "
            f"{PYTHON} -m {module}"
        ),
        conn_timeout=15,
        cmd_timeout=1800,
        execution_timeout=timedelta(minutes=35),
        do_xcom_push=False,
    )


with DAG(
    dag_id="datanexus_daily_pipeline",
    description="DataNexus BD Medallion Lakehouse Pipeline",
    default_args=DEFAULT_ARGS,
    start_date=pendulum.datetime(
        2026, 12, 13,
        tz="Asia/Kolkata"
    ),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    max_active_tasks=1,
    tags=["datanexus", "spark", "delta", "etl"],
) as dag:

    stock_ingestion = pipeline_task(
        "stock_ingestion",
        "src.ingestion.stock_ingestion"
    )

    energy_ingestion = pipeline_task(
        "energy_ingestion",
        "src.ingestion.energy_ingestion"
    )

    esg_ingestion = pipeline_task(
        "esg_ingestion",
        "src.ingestion.esg_ingestion"
    )

    bronze = pipeline_task(
        "bronze_pipeline",
        "src.processing.bronze.bronze_pipeline"
    )

    silver = pipeline_task(
        "silver_pipeline",
        "src.processing.silver.silver_pipeline"
    )

    gold = pipeline_task(
        "gold_pipeline",
        "src.processing.gold.gold_pipeline"
    )

    analytics = pipeline_task(
        "lakehouse_verification",
        "scripts.query_lakehouse"
    )

    warehouse = pipeline_task(
        "hive_warehouse_export",
        "src.warehouse.hive_export"
    )

    [
        stock_ingestion,
        energy_ingestion,
        esg_ingestion
    ] >> bronze

    bronze >> silver >> gold >> analytics >> warehouse
