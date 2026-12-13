import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = ROOT / "data/raw/esg_source.csv"
OUTPUT_PATH = ROOT / "data/raw/esg.csv"


def ingest_esg_data():

    logger.info("Reading ESG source dataset")

    df = pd.read_csv(INPUT_PATH)

    logger.info("Source shape: %s", df.shape)

    df = df.rename(columns={
        "ticker": "symbol",
        "asOf": "rating_date",
        "esgScore.tot": "esg_risk_score",
        "esgScore.env": "environmental_risk_score",
        "esgScore.soc": "social_risk_score",
        "esgScore.gov": "governance_risk_score",
        "esgRating": "risk_rating",
    })

    columns = [
        "symbol",
        "company",
        "sector",
        "industry",
        "rating_date",
        "environmental_risk_score",
        "social_risk_score",
        "governance_risk_score",
        "esg_risk_score",
        "risk_rating",
    ]

    missing = [
        col for col in columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    df = df[columns].copy()

    df["rating_date"] = pd.to_datetime(
        df["rating_date"],
        errors="coerce"
    )

    df["year"] = df["rating_date"].dt.year.astype("Int64")

    score_columns = [
        "environmental_risk_score",
        "social_risk_score",
        "governance_risk_score",
        "esg_risk_score",
    ]

    for column in score_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df["source"] = "Yahoo Finance ESG - archived dataset"

    df = df.sort_values(
        ["symbol", "rating_date"]
    ).reset_index(drop=True)

    df.to_csv(OUTPUT_PATH, index=False)

    logger.info("Total records: %d", len(df))
    logger.info(
        "Companies: %d",
        df["symbol"].nunique()
    )
    logger.info("Saved: %s", OUTPUT_PATH)

    return df


if __name__ == "__main__":

    df = ingest_esg_data()

    print("\nDataset preview:")
    print(df.head())

    print("\nRisk rating distribution:")
    print(df["risk_rating"].value_counts())

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nDataset shape:", df.shape)

    print("\nESG ingestion completed!")
