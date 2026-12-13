import pytest

pytestmark = pytest.mark.integration


def test_root_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "DataNexus BD"


def test_health_endpoint(client):

    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["available_datasets"] == 14
    assert data["missing_datasets"] == []


def test_overview_endpoint(client):

    response = client.get("/api/overview")

    assert response.status_code == 200

    data = response.json()

    assert data["stock_records"] == 2
    assert data["stock_companies"] == 2
    assert data["energy_records"] == 1
    assert data["esg_records"] == 1
    assert data["total_records"] == 4
    assert data["detected_anomalies"] == 10
    assert data["anomaly_rate_pct"] == 10.0


def test_stock_dataset(client):

    response = client.get("/api/data/stocks")

    assert response.status_code == 200
    assert response.json()["total"] == 2


@pytest.mark.parametrize(
    "symbol",
    ["NVDA", "nvda", "Nvda"]
)
def test_stock_filter(client, symbol):

    response = client.get(
        "/api/data/stocks",
        params={"symbol": symbol}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["data"][0]["symbol"] == "NVDA"


def test_country_filter(client):

    response = client.get(
        "/api/data/energy_growth",
        params={"country": "India"}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_year_filter(client):

    response = client.get(
        "/api/data/energy_growth",
        params={"year": 2024}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_pagination(client):

    response = client.get(
        "/api/data/stocks",
        params={
            "limit": 1,
            "offset": 0
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["total"] == 2
    assert len(data["data"]) == 1


def test_pagination_offset(client):

    response = client.get(
        "/api/data/stocks",
        params={
            "limit": 1,
            "offset": 1
        }
    )

    assert response.status_code == 200
    assert response.json()["data"][0]["symbol"] == "AMD"


@pytest.mark.parametrize(
    "limit",
    [0, -1, 10001]
)
def test_invalid_limit(client, limit):

    response = client.get(
        "/api/data/stocks",
        params={"limit": limit}
    )

    assert response.status_code == 422


def test_invalid_offset(client):

    response = client.get(
        "/api/data/stocks",
        params={"offset": -1}
    )

    assert response.status_code == 422


def test_unknown_dataset(client):

    response = client.get("/api/data/unknown")

    assert response.status_code == 404


def test_empty_filter_result(client):

    response = client.get(
        "/api/data/stocks",
        params={"symbol": "UNKNOWN"}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 0
    assert response.json()["data"] == []


def test_anomalies_only(client):

    response = client.get(
        "/api/data/anomalies",
        params={"anomalies_only": True}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["data"][0]["is_anomaly"] is True


def test_model_metrics(client):

    response = client.get("/api/models/metrics")

    assert response.status_code == 200

    data = response.json()

    assert "stock_forecasting" in data
    assert "energy_forecasting" in data
    assert "anomaly_detection" in data


def test_pipeline_status(client):

    response = client.get("/api/pipeline/status")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["available_datasets"] == 14
    assert data["unavailable_datasets"] == 0
    assert data["last_refresh"] is not None


def test_missing_dataset(client, serving_dir):

    (serving_dir / "stocks.json").unlink()

    response = client.get("/api/data/stocks")

    assert response.status_code == 503


def test_degraded_health(client, serving_dir):

    (serving_dir / "stocks.json").unlink()

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "degraded"
    assert "stocks" in response.json()["missing_datasets"]


def test_corrupted_snapshot(client, serving_dir):

    path = serving_dir / "stocks.json"

    path.write_text("invalid JSON")

    response = client.get("/api/pipeline/status")

    assert response.status_code == 200
    assert response.json()["status"] == "degraded"

    stocks = next(
        row
        for row in response.json()["datasets"]
        if row["dataset"] == "stocks"
    )

    assert stocks["status"] == "error"
