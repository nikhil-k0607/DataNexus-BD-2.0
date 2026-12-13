import json
import math

import pytest

from config.settings import DATA_DIR


pytestmark = pytest.mark.ml

SERVING_DIR = DATA_DIR / "serving"


def load_snapshot(name):

    path = SERVING_DIR / f"{name}.json"

    assert path.exists(), f"Missing snapshot: {name}"

    records = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert isinstance(records, list)
    assert records, f"Empty snapshot: {name}"

    return records


@pytest.mark.parametrize(
    "dataset",
    [
        "stock_predictions",
        "energy_predictions",
        "stock_model_metrics",
        "energy_model_metrics",
        "anomalies",
        "anomaly_summary",
    ]
)
def test_model_outputs_available(dataset):

    assert load_snapshot(dataset)


@pytest.mark.parametrize(
    "dataset",
    ["stock_model_metrics", "energy_model_metrics"]
)
def test_valid_error_metrics(dataset):

    for row in load_snapshot(dataset):

        for metric in ["rmse", "mae"]:

            assert math.isfinite(row[metric])
            assert row[metric] >= 0


@pytest.mark.parametrize(
    "dataset",
    ["stock_model_metrics", "energy_model_metrics"]
)
def test_rmse_not_below_mae(dataset):

    for row in load_snapshot(dataset):

        assert row["rmse"] + 1e-8 >= row["mae"]


@pytest.mark.parametrize(
    "dataset",
    ["stock_model_metrics", "energy_model_metrics"]
)
def test_required_evaluation_splits(dataset):

    records = load_snapshot(dataset)

    splits = {row["split"] for row in records}

    assert {"validation", "test"}.issubset(splits)


def test_stock_prediction_values():

    for row in load_snapshot("stock_predictions"):

        assert math.isfinite(row["prediction"])
        assert math.isfinite(row["target_return"])


def test_stock_prediction_temporal_order():

    for row in load_snapshot("stock_predictions"):

        assert row["target_date"] > row["date"]


def test_energy_predictions_non_negative():

    for row in load_snapshot("energy_predictions"):

        assert math.isfinite(row["prediction"])
        assert row["prediction"] >= 0


def test_energy_prediction_temporal_order():

    for row in load_snapshot("energy_predictions"):

        assert row["target_year"] > row["year"]


def test_anomaly_score_values():

    for row in load_snapshot("anomalies"):

        assert math.isfinite(row["anomaly_score"])


def test_anomaly_label_consistency():

    for row in load_snapshot("anomalies"):

        assert row["anomaly_label"] in [-1, 1]

        assert row["is_anomaly"] == (
            row["anomaly_label"] == -1
        )


def test_anomaly_rate_calculation():

    for row in load_snapshot("anomaly_summary"):

        assert row["test_records"] > 0

        assert (
            0 <= row["anomaly_count"]
            <= row["test_records"]
        )

        expected = (
            row["anomaly_count"] /
            row["test_records"]
        ) * 100

        assert abs(
            row["anomaly_rate_pct"] - expected
        ) < 0.011


def test_anomaly_summary_consistency():

    observations = load_snapshot("anomalies")
    summaries = load_snapshot("anomaly_summary")

    for row in summaries:

        selected = [
            record for record in observations
            if record["symbol"] == row["symbol"]
            and record["split"] == "test"
        ]

        assert len(selected) == row["test_records"]

        assert sum(
            record["is_anomaly"]
            for record in selected
        ) == row["anomaly_count"]
