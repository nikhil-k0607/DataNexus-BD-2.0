import json

import joblib
import mlflow
import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest

from config.settings import PROJECT_ROOT, GOLD_DIR

from src.ml.features.stock_features import (
    FEATURE_DIR,
    FEATURE_COLUMNS,
)

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger


logger = get_logger("FinancialAnomalyDetection")

MODEL_DIR = PROJECT_ROOT / "models" / "anomaly"

CONTAMINATION = 0.03


def main():

    spark = get_spark_session(
        "DataNexus-Anomaly-Detection"
    )

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    mlflow.set_tracking_uri(
        f"sqlite:///{PROJECT_ROOT / 'mlflow.db'}"
    )

    mlflow.set_experiment(
        "DataNexus-Financial-Anomaly-Detection"
    )

    try:

        df = (
            spark.read
            .format("delta")
            .load(FEATURE_DIR.resolve().as_uri())
            .select(
                "symbol",
                "date",
                "adjusted_close",
                *FEATURE_COLUMNS
            )
            .toPandas()
        )

        df = df.replace(
            [np.inf, -np.inf],
            np.nan
        ).dropna(subset=FEATURE_COLUMNS)

        df["date"] = pd.to_datetime(df["date"])

        results = []
        summaries = []

        for symbol, group in df.groupby("symbol"):

            group = group.sort_values(
                "date"
            ).copy()

            if len(group) < 100:

                logger.warning(
                    "Insufficient data for %s",
                    symbol
                )

                continue

            split = int(len(group) * 0.80)

            train = group.iloc[:split].copy()
            test = group.iloc[split:].copy()

            with mlflow.start_run(
                run_name=f"isolation_forest_{symbol}"
            ):

                model = IsolationForest(
                    n_estimators=150,
                    contamination=CONTAMINATION,
                    random_state=42,
                    n_jobs=4
                )

                model.fit(
                    train[FEATURE_COLUMNS]
                )

                test["anomaly_label"] = model.predict(
                    test[FEATURE_COLUMNS]
                )

                test["anomaly_score"] = -model.decision_function(
                    test[FEATURE_COLUMNS]
                )

                test["is_anomaly"] = (
                    test["anomaly_label"] == -1
                )

                test["split"] = "test"

                test["model"] = "isolation_forest"

                anomaly_count = int(
                    test["is_anomaly"].sum()
                )

                anomaly_rate = (
                    anomaly_count / len(test)
                )

                summary = {
                    "symbol": symbol,
                    "training_records": len(train),
                    "test_records": len(test),
                    "anomaly_count": anomaly_count,
                    "anomaly_rate_pct": anomaly_rate * 100,
                }

                summaries.append(summary)

                mlflow.log_params({
                    "symbol": symbol,
                    "n_estimators": 150,
                    "contamination": CONTAMINATION,
                    "feature_count": len(FEATURE_COLUMNS),
                    "training_records": len(train),
                })

                mlflow.log_metrics({
                    "test_records": len(test),
                    "anomaly_count": anomaly_count,
                    "anomaly_rate": anomaly_rate,
                })

                joblib.dump(
                    model,
                    MODEL_DIR / f"{symbol}.joblib"
                )

                results.append(test)

                logger.info(
                    "%s | Test records: %d | "
                    "Anomalies: %d | Rate: %.2f%%",
                    symbol,
                    len(test),
                    anomaly_count,
                    anomaly_rate * 100
                )

        if not results:
            raise RuntimeError(
                "No anomaly models were trained"
            )

        output = pd.concat(
            results,
            ignore_index=True
        )

        output["date"] = output["date"].dt.date

        result_df = spark.createDataFrame(output)

        (
            result_df.write
            .format("delta")
            .mode("overwrite")
            .option("overwriteSchema", True)
            .save(
                (
                    GOLD_DIR / "gold_stock_anomalies"
                ).resolve().as_uri()
            )
        )

        summary_df = spark.createDataFrame(
            summaries
        )

        (
            summary_df.write
            .format("delta")
            .mode("overwrite")
            .option("overwriteSchema", True)
            .save(
                (
                    GOLD_DIR / "gold_anomaly_summary"
                ).resolve().as_uri()
            )
        )

        metadata = {
            "algorithm": "IsolationForest",
            "features": FEATURE_COLUMNS,
            "contamination": CONTAMINATION,
            "training_fraction": 0.80,
            "models": [
                row["symbol"] for row in summaries
            ]
        }

        (MODEL_DIR / "metadata.json").write_text(
            json.dumps(metadata, indent=2)
        )

        print("\n===== ANOMALY SUMMARY =====")

        summary_df.show(truncate=False)

        print("\n===== TOP ANOMALOUS OBSERVATIONS =====")

        (
            result_df
            .filter("is_anomaly = true")
            .select(
                "symbol",
                "date",
                "daily_return",
                "volatility_20",
                "anomaly_score"
            )
            .orderBy(
                "anomaly_score",
                ascending=False
            )
            .show(20, truncate=False)
        )

        logger.info(
            "Total evaluated observations: %d",
            len(output)
        )

        logger.info(
            "Total detected anomalies: %d",
            int(output["is_anomaly"].sum())
        )

        logger.info(
            "Anomaly detection completed successfully"
        )

    finally:

        spark.stop()


if __name__ == "__main__":
    main()
