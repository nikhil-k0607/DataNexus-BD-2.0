import pytest

from src.utils.spark_session import get_spark_session


@pytest.fixture(scope="session")
def spark():

    session = get_spark_session(
        "DataNexus-DataQuality-Tests"
    )

    session.sparkContext.setLogLevel("ERROR")

    yield session

    session.stop()
