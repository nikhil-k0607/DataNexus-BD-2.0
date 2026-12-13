import pytest

from pyspark.sql import functions as F

from config.settings import BRONZE_DIR, DATASETS


pytestmark = pytest.mark.data_quality

DATASET_NAMES = ["stocks", "renewable_energy", "esg"]

REQUIRED_METADATA = {
    "_ingestion_timestamp",
    "_source_file",
    "_dataset_name",
    "_batch_id",
}


@pytest.fixture(scope="module", params=DATASET_NAMES)
def bronze_df(spark, request):

    name = request.param

    path = BRONZE_DIR / DATASETS[name]["bronze_table"]

    return (
        spark.read
        .format("delta")
        .load(path.resolve().as_uri())
    )


def test_bronze_not_empty(bronze_df):

    assert bronze_df.count() > 0


def test_bronze_metadata_columns(bronze_df):

    assert REQUIRED_METADATA.issubset(
        set(bronze_df.columns)
    )


def test_ingestion_timestamp_not_null(bronze_df):

    assert bronze_df.filter(
        F.col("_ingestion_timestamp").isNull()
    ).count() == 0


def test_batch_id_not_null(bronze_df):

    assert bronze_df.filter(
        F.col("_batch_id").isNull()
    ).count() == 0


def test_source_file_not_null(bronze_df):

    assert bronze_df.filter(
        F.col("_source_file").isNull()
    ).count() == 0
