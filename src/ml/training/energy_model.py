import mlflow

from pyspark.sql import functions as F
from pyspark.sql.window import Window

from pyspark.ml import Pipeline
from pyspark.ml.feature import (
    StringIndexer,
    OneHotEncoder,
    VectorAssembler,
)
from pyspark.ml.regression import (
    LinearRegression,
    RandomForestRegressor,
)
from pyspark.ml.evaluation import RegressionEvaluator

from config.settings import (
    PROJECT_ROOT,
    SILVER_DIR,
    GOLD_DIR,
)

from src.utils.spark_session import get_spark_session
from src.utils.logger import get_logger

logger = get_logger("EnergyForecasting")

MODEL_DIR = PROJECT_ROOT / "models" / "energy"

LABEL = "target_generation_gwh"


def build_features(df):

    window = (
        Window.partitionBy(
            "country_code", "technology"
        ).orderBy("year")
    )

    return (
        df
        .withColumn(
            "previous_year",
            F.lag("year").over(window)
        )
        .withColumn(
            "generation_lag_1",
            F.lag("generation_gwh").over(window)
        )
        .withColumn(
            "generation_growth",
            F.try_divide(
                F.col("generation_gwh")
                - F.col("generation_lag_1"),
                F.col("generation_lag_1")
            )
        )
        .withColumn(
            LABEL,
            F.lead("generation_gwh").over(window)
        )
        .withColumn(
            "target_year",
            F.lead("year").over(window)
        )
        .filter(
            (F.col("target_year") == F.col("year") + 1)
            & (F.col("previous_year") == F.col("year") - 1)
        )
        .dropna(subset=[
            "generation_gwh",
            "generation_lag_1",
            "generation_growth",
            LABEL,
        ])
    )


def build_pipeline(estimator):

    country_index = StringIndexer(
        inputCol="country_code",
        outputCol="country_index",
        handleInvalid="keep"
    )

    technology_index = StringIndexer(
        inputCol="technology",
        outputCol="technology_index",
        handleInvalid="keep"
    )

    encoder = OneHotEncoder(
        inputCols=[
            "country_index",
            "technology_index"
        ],
        outputCols=[
            "country_vector",
            "technology_vector"
        ]
    )

    assembler = VectorAssembler(
        inputCols=[
            "year",
            "generation_gwh",
            "generation_lag_1",
            "generation_growth",
            "country_vector",
            "technology_vector",
        ],
        outputCol="features"
    )

    return Pipeline(stages=[
        country_index,
        technology_index,
        encoder,
        assembler,
        estimator
    ])


def evaluate(df):

    return {
        metric: float(
            RegressionEvaluator(
                labelCol=LABEL,
                predictionCol="prediction",
                metricName=metric
            ).evaluate(df)
        )
        for metric in ["mae", "rmse", "r2"]
    }


def main():

    spark = get_spark_session(
        "DataNexus-Energy-Forecasting"
    )

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    mlflow.set_tracking_uri(
        f"sqlite:///{PROJECT_ROOT / 'mlflow.db'}"
    )

    mlflow.set_experiment(
        "DataNexus-Energy-Forecasting"
    )

    try:

        source = SILVER_DIR / "silver_renewable_energy"

        df = (
            spark.read
            .format("delta")
            .load(source.resolve().as_uri())
        )

        features = build_features(df).persist()

        years = [
            row.target_year
            for row in features
            .select("target_year")
            .distinct()
            .orderBy("target_year")
            .collect()
        ]

        if len(years) < 4:
            raise RuntimeError(
                "Insufficient historical years"
            )

        validation_year = years[-2]
        test_year = years[-1]

        train = features.filter(
            F.col("target_year") < validation_year
        )

        validation = features.filter(
            F.col("target_year") == validation_year
        )

        test = features.filter(
            F.col("target_year") == test_year
        )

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
                labelCol=LABEL,
                featuresCol="features",
                maxIter=100,
                regParam=0.1,
            ),
            "random_forest": RandomForestRegressor(
                labelCol=LABEL,
                featuresCol="features",
                numTrees=30,
                maxDepth=6,
                seed=42,
            ),
        }

        results = []
        trained_models = {}

        baseline = evaluate(
            validation.withColumn(
                "prediction",
                F.col("generation_gwh")
            )
        )

        results.append({
            "model": "persistence_baseline",
            "split": "validation",
            **baseline
        })

        with mlflow.start_run(
            run_name="persistence_baseline"
        ):
            mlflow.log_metrics({
                f"validation_{k}": v
                for k, v in baseline.items()
            })

        for name, estimator in estimators.items():

            logger.info("Training: %s", name)

            with mlflow.start_run(run_name=name):

                model = build_pipeline(
                    estimator
                ).fit(train)

                predictions = model.transform(
                    validation
                ).withColumn(
                    "prediction",
                    F.greatest(
                        F.col("prediction"),
                        F.lit(0.0)
                    )
                )

                metrics = evaluate(predictions)

                trained_models[name] = model

                mlflow.log_params({
                    "validation_year": validation_year,
                    "test_year": test_year,
                    **counts
                })

                mlflow.log_metrics({
                    f"validation_{k}": v
                    for k, v in metrics.items()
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

        if best_name == "persistence_baseline":

            predictions = test.withColumn(
                "prediction",
                F.col("generation_gwh")
            )

        else:

            predictions = trained_models[
                best_name
            ].transform(test).withColumn(
                "prediction",
                F.greatest(
                    F.col("prediction"),
                    F.lit(0.0)
                )
            )

        test_metrics = evaluate(predictions)

        results.append({
            "model": best_name,
            "split": "test",
            **test_metrics
        })

        if best_name != "persistence_baseline":

            results.append({
                "model": "persistence_baseline",
                "split": "test",
                **evaluate(
                    test.withColumn(
                        "prediction",
                        F.col("generation_gwh")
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
                f"test_{k}": v
                for k, v in test_metrics.items()
            })

        output = (
            predictions.select(
                "country",
                "country_code",
                "technology",
                "year",
                "target_year",
                "generation_gwh",
                LABEL,
                "prediction"
            )
            .withColumn(
                "model",
                F.lit(best_name)
            )
            .withColumn(
                "prediction_error",
                F.col(LABEL) - F.col("prediction")
            )
        )

        output.write.format("delta").mode(
            "overwrite"
        ).option(
            "overwriteSchema", True
        ).save(
            (
                GOLD_DIR / "gold_energy_predictions"
            ).resolve().as_uri()
        )

        metrics_df = spark.createDataFrame(results)

        metrics_df.write.format("delta").mode(
            "overwrite"
        ).option(
            "overwriteSchema", True
        ).save(
            (
                GOLD_DIR / "gold_energy_model_metrics"
            ).resolve().as_uri()
        )

        metrics_df.show(truncate=False)

        print("\nSelected model:", best_name)
        print("Test year:", test_year)
        print("Test metrics:", test_metrics)

        features.unpersist()

        logger.info(
            "Energy forecasting completed successfully"
        )

    finally:

        spark.stop()


if __name__ == "__main__":
    main()
