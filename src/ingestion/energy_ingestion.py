import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = ROOT / "data/raw/owid_energy_source.csv"
OUTPUT_PATH = ROOT / "data/raw/renewable_energy.csv"

TECHNOLOGIES = {
    "Solar": [
        "solar_electricity_twh",
        "solar_electricity"
    ],
    "Wind": [
        "wind_electricity_twh",
        "wind_electricity"
    ],
    "Hydropower": [
        "hydro_electricity_twh",
        "hydro_electricity"
    ],
    "Bioenergy": [
        "biofuel_electricity_twh",
        "biofuel_electricity"
    ],
}


def ingest_energy_data():
    logger.info("Reading renewable energy source")

    df = pd.read_csv(INPUT_PATH, low_memory=False)

    logger.info("Source shape: %s", df.shape)

    df = df.rename(columns={
        "iso_code": "country_code"
    })

    required = ["country", "country_code", "year"]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    # Exclude regional aggregates
    df = df[
        df["country_code"].str.fullmatch(
            r"[A-Z]{3}", na=False
        )
    ].copy()

    # Retain historical records from 2016
    df = df[df["year"] >= 2016].copy()

    frames = []

    for technology, candidates in TECHNOLOGIES.items():

        column = next(
            (c for c in candidates if c in df.columns),
            None
        )

        if column is None:
            logger.warning(
                "Column unavailable for %s", technology
            )
            continue

        temp = df[required + [column]].copy()

        temp = temp.rename(columns={
            column: "generation_twh"
        })

        temp["technology"] = technology

        temp["generation_twh"] = pd.to_numeric(
            temp["generation_twh"],
            errors="coerce"
        )

        temp = temp.dropna(
            subset=["generation_twh"]
        )

        # Convert TWh to GWh
        temp["generation_gwh"] = (
            temp["generation_twh"] * 1000
        )

        temp["source"] = "Our World in Data"
        temp["source_column"] = column

        frames.append(temp)

    if not frames:
        raise RuntimeError(
            "No supported energy columns found"
        )

    result = pd.concat(frames, ignore_index=True)

    result = result[
        [
            "country",
            "country_code",
            "year",
            "technology",
            "generation_gwh",
            "source",
            "source_column"
        ]
    ]

    result = result.sort_values(
        ["country", "year", "technology"]
    ).reset_index(drop=True)

    result.to_csv(OUTPUT_PATH, index=False)

    logger.info("Total records: %d", len(result))
    logger.info(
        "Countries: %d", result["country"].nunique()
    )
    logger.info("Saved: %s", OUTPUT_PATH)

    return result


if __name__ == "__main__":
    df = ingest_energy_data()

    print("\nDataset preview:")
    print(df.head(10))

    print("\nRecords by technology:")
    print(df.groupby("technology").size())

    print("\nDataset shape:", df.shape)

    print("\nRenewable energy ingestion completed!")
