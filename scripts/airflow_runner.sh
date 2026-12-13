#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$HOME/Projects/DataNexus-BD"

cd "$PROJECT_ROOT"

source .venv/bin/activate

export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export HADOOP_HOME=/opt/hadoop
export PATH="$JAVA_HOME/bin:$HADOOP_HOME/bin:$PATH"

STAGE="${1:-}"

echo "======================================"
echo "DataNexus BD - Airflow Task"
echo "Stage: $STAGE"
echo "Started: $(date -Iseconds)"
echo "======================================"

case "$STAGE" in

    stocks)
        python -m src.ingestion.stock_ingestion
        ;;

    energy)
        python -m src.ingestion.energy_ingestion
        ;;

    esg)
        python -m src.ingestion.esg_ingestion
        ;;

    bronze)
        python pipeline.py --stage bronze
        ;;

    silver)
        python pipeline.py --stage silver
        ;;

    gold)
        python pipeline.py --stage gold
        ;;

    analytics)
        python -m scripts.query_lakehouse
        ;;

    data_quality)
        python -m pytest tests/data_quality/ -v
        ;;

    stock_features)
        python -m src.ml.features.stock_features
        ;;

    stock_forecasting)
        python -m src.ml.training.stock_model
        ;;

    energy_forecasting)
        python -m src.ml.training.energy_model
        ;;

    anomaly_detection)
        python -m src.ml.training.anomaly_model
        ;;

    api_export)
        python -m src.warehouse.api_export
        ;;

    ml_validation)
        python -m pytest tests/ml/ -v
        ;;

    warehouse)
        python -m src.warehouse.hive_export
        ;;

    serving_validation)
        python -m pytest tests/integration/ -v

        python - <<'PY'
import json
from pathlib import Path

from api.main import DATASETS

directory = Path("data/serving")

for dataset in sorted(DATASETS):
    path = directory / f"{dataset}.json"

    assert path.is_file(), f"Missing: {dataset}"

    records = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert isinstance(records, list)
    assert records, f"Empty dataset: {dataset}"

    print(f"{dataset}: {len(records)} records")

print("All serving snapshots validated.")
PY
        ;;

    *)
        echo "Unsupported pipeline stage: $STAGE"
        exit 1
        ;;

esac

echo "======================================"
echo "Completed: $(date -Iseconds)"
echo "Stage completed successfully: $STAGE"
echo "======================================"
