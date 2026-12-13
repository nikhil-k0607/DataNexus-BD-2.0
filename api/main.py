import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


ROOT = Path(__file__).resolve().parents[1]
SERVING_DIR = ROOT / "data" / "serving"

app = FastAPI(
    title="DataNexus BD API",
    description=(
        "Semiconductor, Renewable Energy "
        "and ESG Analytics Platform"
    ),
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

DATASETS = {
    "stocks",
    "indicators",
    "risk",
    "energy",
    "energy_growth",
    "energy_technology",
    "esg",
    "esg_sectors",
    "stock_predictions",
    "stock_model_metrics",
    "energy_predictions",
    "energy_model_metrics",
    "anomalies",
    "anomaly_summary",
}


def load_data(name):

    if name not in DATASETS:
        raise HTTPException(
            status_code=404,
            detail="Unknown dataset"
        )

    path = SERVING_DIR / f"{name}.json"

    if not path.is_file():
        raise HTTPException(
            status_code=503,
            detail=f"Dataset unavailable: {name}"
        )

    return json.loads(
        path.read_text(encoding="utf-8")
    )


@app.get("/")
def root():

    return {
        "project": "DataNexus BD",
        "version": "1.0.0",
        "documentation": "/docs",
        "status": "running"
    }


@app.get("/api/health")
def health():

    missing = [
        name for name in sorted(DATASETS)
        if not (SERVING_DIR / f"{name}.json").is_file()
    ]

    return {
        "status": "degraded" if missing else "healthy",
        "available_datasets": len(DATASETS) - len(missing),
        "missing_datasets": missing
    }


@app.get("/api/overview")
def overview():

    stocks = load_data("stocks")
    energy = load_data("energy_growth")
    esg = load_data("esg")
    anomalies = load_data("anomaly_summary")

    evaluated = sum(
        row["test_records"] for row in anomalies
    )

    detected = sum(
        row["anomaly_count"] for row in anomalies
    )

    return {
        "stock_records": len(stocks),
        "stock_companies": len({
            row["symbol"] for row in stocks
        }),
        "energy_records": len(energy),
        "energy_countries": len({
            row["country_code"] for row in energy
        }),
        "esg_records": len(esg),
        "esg_companies": len({
            row["symbol"] for row in esg
        }),
        "total_records": (
            len(stocks) + len(energy) + len(esg)
        ),
        "evaluated_observations": evaluated,
        "detected_anomalies": detected,
        "anomaly_rate_pct": round(
            detected / evaluated * 100, 2
        ) if evaluated else None,
        "gold_datasets": len(DATASETS)
    }


@app.get("/api/data/{dataset}")
def get_dataset(
    dataset: str,
    symbol: str | None = None,
    country: str | None = None,
    technology: str | None = None,
    sector: str | None = None,
    year: int | None = None,
    anomalies_only: bool = False,
    limit: int = Query(100, ge=1, le=10000),
    offset: int = Query(0, ge=0),
):

    records = load_data(dataset)

    filters = {
        "symbol": symbol,
        "country": country,
        "technology": technology,
        "sector": sector,
        "year": year
    }

    for key, value in filters.items():

        if value is not None:

            records = [
                row for row in records
                if str(row.get(key, "")).casefold()
                == str(value).casefold()
            ]

    if anomalies_only:

        records = [
            row for row in records
            if row.get("is_anomaly") is True
        ]

    return {
        "dataset": dataset,
        "total": len(records),
        "limit": limit,
        "offset": offset,
        "data": records[offset:offset + limit]
    }


@app.get("/api/models/metrics")
def model_metrics():

    return {
        "stock_forecasting": load_data(
            "stock_model_metrics"
        ),
        "energy_forecasting": load_data(
            "energy_model_metrics"
        ),
        "anomaly_detection": load_data(
            "anomaly_summary"
        )
    }


@app.get("/api/pipeline/status")
def pipeline_status():

    from datetime import datetime, timezone

    datasets = []

    for name in sorted(DATASETS):

        path = SERVING_DIR / f"{name}.json"

        item = {
            "dataset": name,
            "status": "missing",
            "records": None,
            "size_kb": None,
            "last_updated": None,
        }

        if path.is_file():

            try:

                stat = path.stat()

                records = json.loads(
                    path.read_text(encoding="utf-8")
                )

                if not isinstance(records, list):
                    raise ValueError("Expected JSON records")

                item.update({
                    "status": "available",
                    "records": len(records),
                    "size_kb": round(
                        stat.st_size / 1024, 2
                    ),
                    "last_updated": datetime.fromtimestamp(
                        stat.st_mtime,
                        tz=timezone.utc
                    ).isoformat(),
                })

            except (OSError, ValueError):

                item["status"] = "error"

        datasets.append(item)

    available = [
        row for row in datasets
        if row["status"] == "available"
    ]

    timestamps = [
        row["last_updated"]
        for row in available
        if row["last_updated"]
    ]

    return {
        "status": (
            "healthy"
            if len(available) == len(DATASETS)
            else "degraded"
        ),
        "total_datasets": len(DATASETS),
        "available_datasets": len(available),
        "unavailable_datasets": (
            len(DATASETS) - len(available)
        ),
        "total_serving_records": sum(
            row["records"] for row in available
        ),
        "total_size_kb": round(
            sum(row["size_kb"] for row in available),
            2
        ),
        "last_refresh": (
            max(timestamps) if timestamps else None
        ),
        "datasets": datasets,
    }
