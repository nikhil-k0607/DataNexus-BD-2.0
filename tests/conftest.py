import json

import pytest
from fastapi.testclient import TestClient

import api.main as api_module


@pytest.fixture
def serving_dir(tmp_path, monkeypatch):

    monkeypatch.setattr(
        api_module,
        "SERVING_DIR",
        tmp_path
    )

    datasets = {
        name: []
        for name in api_module.DATASETS
    }

    datasets["stocks"] = [
        {
            "symbol": "NVDA",
            "date": "2025-01-02",
            "adjusted_close": 100.0
        },
        {
            "symbol": "AMD",
            "date": "2025-01-02",
            "adjusted_close": 120.0
        }
    ]

    datasets["energy_growth"] = [
        {
            "country": "India",
            "country_code": "IND",
            "technology": "Solar",
            "year": 2024,
            "generation_gwh": 1000.0
        }
    ]

    datasets["esg"] = [
        {
            "symbol": "NVDA",
            "sector": "Technology",
            "esg_risk_score": 15.0
        }
    ]

    datasets["anomaly_summary"] = [
        {
            "symbol": "NVDA",
            "training_records": 400,
            "test_records": 100,
            "anomaly_count": 10,
            "anomaly_rate_pct": 10.0
        }
    ]

    datasets["anomalies"] = [
        {
            "symbol": "NVDA",
            "is_anomaly": True,
            "anomaly_score": 0.1
        },
        {
            "symbol": "NVDA",
            "is_anomaly": False,
            "anomaly_score": -0.1
        }
    ]

    for name, records in datasets.items():

        path = tmp_path / f"{name}.json"

        path.write_text(
            json.dumps(records),
            encoding="utf-8"
        )

    return tmp_path


@pytest.fixture
def client(serving_dir):

    with TestClient(api_module.app) as test_client:
        yield test_client
