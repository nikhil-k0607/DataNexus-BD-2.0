import argparse
import subprocess
import sys
import time

from src.utils.logger import get_logger


logger = get_logger("DataNexusPipeline")


STAGES = {
    "stocks": "src.ingestion.stock_ingestion",
    "energy": "src.ingestion.energy_ingestion",
    "esg": "src.ingestion.esg_ingestion",
    "bronze": "src.processing.bronze.bronze_pipeline",
    "silver": "src.processing.silver.silver_pipeline",
    "gold": "src.processing.gold.gold_pipeline",
}


def run_stage(stage):

    module = STAGES[stage]

    logger.info("Starting stage: %s", stage)

    start = time.perf_counter()

    subprocess.run(
        [sys.executable, "-m", module],
        check=True
    )

    duration = time.perf_counter() - start

    logger.info(
        "Stage %s completed in %.2f seconds",
        stage,
        duration
    )


def main():

    parser = argparse.ArgumentParser(
        description="DataNexus BD Pipeline"
    )

    parser.add_argument(
        "--stage",
        choices=["all", "batch", *STAGES.keys()],
        default="batch"
    )

    args = parser.parse_args()

    if args.stage == "all":
        stages = list(STAGES.keys())

    elif args.stage == "batch":
        stages = ["bronze", "silver", "gold"]

    else:
        stages = [args.stage]

    start = time.perf_counter()

    try:

        logger.info("DataNexus pipeline started")

        for stage in stages:
            run_stage(stage)

        logger.info(
            "Pipeline completed in %.2f seconds",
            time.perf_counter() - start
        )

    except Exception:

        logger.exception("DataNexus pipeline failed")
        raise


if __name__ == "__main__":
    main()
