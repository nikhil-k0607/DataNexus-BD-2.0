import logging
from datetime import date
from pathlib import Path

import pandas as pd
import yfinance as yf

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_ROOT / "data" / "raw" / "stocks.csv"

COMPANIES = {
    "NVDA": "NVIDIA",
    "AMD": "Advanced Micro Devices",
    "INTC": "Intel",
    "TSM": "Taiwan Semiconductor",
    "AVGO": "Broadcom",
    "QCOM": "Qualcomm",
    "ASML": "ASML Holding",
}

START_DATE = "2016-01-01"
END_DATE = date.today().isoformat()


def fetch_stock_data():
    frames = []
    failed = []

    for symbol, company in COMPANIES.items():
        logger.info("Downloading %s (%s)", company, symbol)

        try:
            df = yf.download(
                symbol,
                start=START_DATE,
                end=END_DATE,
                interval="1d",
                auto_adjust=False,
                multi_level_index=False,
                progress=False,
                threads=False,
            )

            if df is None or df.empty:
                raise ValueError("No data returned")

            df = df.reset_index()

            df = df.rename(columns={
                "Date": "date",
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Adj Close": "adjusted_close",
                "Volume": "volume",
            })

            df["symbol"] = symbol
            df["company"] = company
            df["sector"] = "Semiconductor"
            df["currency"] = "USD"
            df["source"] = "Yahoo Finance"

            columns = [
                "date",
                "symbol",
                "company",
                "sector",
                "open",
                "high",
                "low",
                "close",
                "adjusted_close",
                "volume",
                "currency",
                "source",
            ]

            df = df[columns]

            frames.append(df)

            logger.info(
                "%s: %d records downloaded",
                symbol,
                len(df)
            )

        except Exception as error:
            logger.error("%s: %s", symbol, error)
            failed.append(symbol)

    if failed:
        raise RuntimeError(
            f"Ingestion incomplete. Failed symbols: {failed}"
        )

    if not frames:
        raise RuntimeError("No stock data downloaded")

    result = pd.concat(frames, ignore_index=True)

    result = result.sort_values(
        ["symbol", "date"]
    ).reset_index(drop=True)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    result.to_csv(OUTPUT_PATH, index=False)

    logger.info("Total records: %d", len(result))
    logger.info("Saved dataset: %s", OUTPUT_PATH)

    return result


if __name__ == "__main__":
    df = fetch_stock_data()

    print("\nDataset preview:")
    print(df.head())

    print("\nRecords per company:")
    print(df.groupby("symbol").size())

    print("\nDataset shape:", df.shape)
    print("\nStock ingestion completed successfully!")
