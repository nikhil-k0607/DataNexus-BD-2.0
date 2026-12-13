import math

import mlflow

from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.regression import (
    LinearRegression,
    RandomForestRegressor,
    GBTRegressor,
)
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.sql import functions as F

from config.settings import PROJECT_ROOT, GOLD_DIR

from src.ml.features.stock_features import (
    FEATURE_DIR,
    FEATURE_COLUMNS,
)

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger


logger = get_logger("StockModelTraining")

MODEL_DIR = PROJECT_ROOT / "models" / "stock"

METRICS = ["rmse", "mae", "r2"]

LABEL = "target_return"


def chronological_split(df):

    dates = [
        row.date
        for row in df.select("date")
        .distinct()
        .orderBy("date")
        .collect()
    ]

    if len(dates) < 30:
        raise ValueError("Insufficient trading dates")

    train_end = dates[int(len(dates) * 0.70)]
    validation_end = dates[int(len(dates) * 0.85)]

    train = df.filter(
        F.col("target_date") < F.lit(train_end)
    )

    validation = df.filter(
        (F.col("date") >= F.lit(train_end))
        & (
            F.col("target_date")
            < F.lit(validation_end)
        )
    )

    test = df.filter(
        F.col("date") >= F.lit(validation_end)
    )

    return train, validation, test


def evaluate(predictions):

    metrics = {}

    for metric in METRICS:

        evaluator = RegressionEvaluator(
            labelCol=LABEL,
            predictionCol="prediction",
            metricName=metric,
        )

        metrics[metric] = float(
            evaluator.evaluate(predictions)
        )

    direction = predictions.select(
        F.avg(
            F.when(
                F.signum(F.col(LABEL))
                == F.signum(F.col("prediction")),
                1.0
            ).otherwise(0.0)
        ).alias("directional_accuracy")
    ).first()

    metrics["directional_accuracy"] = float(
        direction.directional_accuracy
    )

    return metrics


def build_pipeline(estimator):

    assembler = VectorAssembler(
        inputCols=FEATURE_COLUMNS,
        outputCol="raw_features",
        handleInvalid="error",
    )

    scaler = StandardScaler(
        inputCol="raw_features",
        outputCol="features",
        withMean=True,
        withStd=True,
    )

    return Pipeline(
        stages=[assembler, scaler, estimator]
    )


def main():

    spark = get_spark_session(
        "DataNexus-Stock-ML"
    )

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    mlflow.set_tracking_uri(
        f"sqlite:///{PROJECT_ROOT / 'mlflow.db'}"
    )

    mlflow.set_experiment(
        "DataNexus-Stock-Forecasting"
    )

    try:

        df = (
            spark.read
            .format("delta")
            .load(
                FEATURE_DIR.resolve().as_uri()
            )
        )

        train, validation, test = (
            chronological_split(df)
        )

        train = train.persist()
        validation = validation.persist()
        test = test.persist()

        counts = {
            "train": train.count(),
            "validation": validation.count(),
            "test": test.count(),
        }

        if min(counts.values()) == 0:
            raise RuntimeError("Empty dataset split")

        logger.info("Dataset splits: %s", counts)

        estimators = {
            "linear_regression": LinearRegression(
                featuresCol="features",
                labelCol=LABEL,
                maxIter=100,
                regParam=0.01,
            ),

            "random_forest": RandomForestRegressor(
                featuresCol="features",
                labelCol=LABEL,
                numTrees=30,
                maxDepth=5,
                seed=42,
            ),

            "gradient_boosted_trees": GBTRegressor(
                featuresCol="features",
                labelCol=LABEL,
                maxIter=30,
                maxDepth=4,
                seed=42,
            ),
        }

        results = []
        trained_models = {}

        baseline = evaluate(
            validation.withColumn(
                "prediction",
                F.lit(0.0)
            )
        )

        results.append({
            "model": "zero_return_baseline",
            "split": "validation",
            **baseline
        })

        with mlflow.start_run(
            run_name="zero_return_baseline"
        ):
            mlflow.log_metrics({
                f"validation_{key}": value
                for key, value in baseline.items()
                if math.isfinite(value)
            })

        for name, estimator in estimators.items():

            logger.info("Training: %s", name)

            with mlflow.start_run(run_name=name):

                mlflow.log_params({
                    "model": name,
                    "feature_count": len(FEATURE_COLUMNS),
                    **counts,
                })

                model = build_pipeline(
                    estimator
                ).fit(train)

                predictions = model.transform(
                    validation
                )

                metrics = evaluate(predictions)

                trained_models[name] = model

                mlflow.log_metrics({
                    f"validation_{key}": value
                    for key, value in metrics.items()
                    if math.isfinite(value)
                })

                results.append({
                    "model": name,
                    "split": "validation",
                    **metrics
                })

                model.write().overwrite().save(
                    str(MODEL_DIR / name)
                )

                logger.info(
                    "%s metrics: %s",
                    name,
                    metrics
                )

        best = min(
            results,
            key=lambda row: row["rmse"]
        )

        best_name = best["model"]

        logger.info(
            "Best validation model: %s",
            best_name
        )

        if best_name == "zero_return_baseline":

            predictions = test.withColumn(
                "prediction",
                F.lit(0.0)
            )

        else:

            predictions = trained_models[
                best_name
            ].transform(test)

        test_metrics = evaluate(predictions)

        results.append({
            "model": best_name,
            "split": "test",
            **test_metrics
        })

        if best_name != "zero_return_baseline":

            results.append({
                "model": "zero_return_baseline",
                "split": "test",
                **evaluate(
                    test.withColumn(
                        "prediction",
                        F.lit(0.0)
                    )
                )
            })

        with mlflow.start_run(
            run_name="final_test_evaluation"
        ):

            mlflow.log_param(
                "selected_model",
                best_name
            )

            mlflow.log_metrics({
                f"test_{key}": value
                for key, value in test_metrics.items()
                if math.isfinite(value)
            })

        metrics_df = spark.createDataFrame(
            results
        )

        (
            metrics_df.write
            .format("delta")
            .mode("overwrite")
            .option("overwriteSchema", True)
            .save(
                (
                    GOLD_DIR / "gold_ml_model_metrics"
                ).resolve().as_uri()
            )
        )

        output = (
            predictions.select(
                "symbol",
                "date",
                "target_date",
                "adjusted_close",
                "target_return",
                "prediction"
            )
            .withColumn(
                "model",
                F.lit(best_name)
            )
            .withColumn(
                "prediction_error",
                F.col("target_return")
                - F.col("prediction")
            )
            .withColumn(
                "predicted_return_pct",
                F.col("prediction") * 100
            )
            .withColumn(
                "actual_return_pct",
                F.col("target_return") * 100
            )
        )

        (
            output.write
            .format("delta")
            .mode("overwrite")
            .option("overwriteSchema", True)
            .save(
                (
                    GOLD_DIR / "gold_stock_predictions"
                ).resolve().as_uri()
            )
        )

        print("\nMODEL COMPARISON")

        metrics_df.orderBy(
            "split", "rmse"
        ).show(truncate=False)

        print("\nSELECTED MODEL:", best_name)

        print("\nTEST METRICS:", test_metrics)

        logger.info(
            "Stock model training completed successfully"
        )

    finally:

        spark.stop()


if __name__ == "__main__":
    main()
