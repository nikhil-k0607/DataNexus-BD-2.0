import argparse
import hashlib
import json
import time
from datetime import datetime, timezone

import pandas as pd
from confluent_kafka import Producer

from config.settings import (
    RAW_DIR,
    DATASETS,
    KAFKA_TOPICS,
    KAFKA_BOOTSTRAP_SERVERS,
)

from src.utils.logger import get_logger

logger = get_logger("KafkaProducer")

EVENT_TYPES = {
    "stocks": "stock_price",
    "renewable_energy": "energy_generation",
    "esg": "esg_rating",
}

BUSINESS_KEYS = {
    "stocks": ["symbol", "date"],
    "renewable_energy": [
        "country_code", "year", "technology"
    ],
    "esg": ["symbol", "rating_date"],
}

PARTITION_KEYS = {
    "stocks": ["symbol"],
    "renewable_energy": ["country_code", "technology"],
    "esg": ["symbol"],
}


class DataNexusProducer:

    def __init__(self):
        self.delivered = 0
        self.failed = 0

        self.producer = Producer({
            "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
            "client.id": "datanexus-producer",
            "enable.idempotence": True,
            "acks": "all",
            "compression.type": "gzip",
            "linger.ms": 20,
            "delivery.timeout.ms": 30000,
        })

    def delivery_callback(self, error, message):
        if error is not None:
            self.failed += 1
            logger.error("Delivery failed: %s", error)
        else:
            self.delivered += 1

    def create_event(self, dataset, record):
        identity = {
            "dataset": dataset,
            "business_key": {
                col: record[col]
                for col in BUSINESS_KEYS[dataset]
            }
        }

        event_id = hashlib.sha256(
            json.dumps(
                identity,
                sort_keys=True
            ).encode("utf-8")
        ).hexdigest()

        return {
            "event_id": event_id,
            "event_type": EVENT_TYPES[dataset],
            "event_timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "schema_version": 1,
            "dataset": dataset,
            "is_replay": True,
            "payload": record,
        }

    def publish_dataset(self, dataset, limit=None, delay=0):
        path = RAW_DIR / DATASETS[dataset]["filename"]
        topic = KAFKA_TOPICS[dataset]

        if not path.is_file():
            raise FileNotFoundError(path)

        df = pd.read_csv(path)

        if limit is not None:
            df = df.head(limit)

        records = json.loads(
            df.to_json(orient="records", date_format="iso")
        )

        logger.info(
            "Publishing %d events to %s",
            len(records),
            topic
        )

        for record in records:
            event = self.create_event(dataset, record)

            key = ":".join(
                str(record[col])
                for col in PARTITION_KEYS[dataset]
            )

            value = json.dumps(
                event,
                allow_nan=False
            ).encode("utf-8")

            while True:
                try:
                    self.producer.produce(
                        topic=topic,
                        key=key.encode("utf-8"),
                        value=value,
                        callback=self.delivery_callback
                    )
                    break

                except BufferError:
                    self.producer.poll(1)

            self.producer.poll(0)

            if delay > 0:
                time.sleep(delay)

        remaining = self.producer.flush(60)

        if remaining or self.failed:
            raise RuntimeError(
                f"Failed: {self.failed}, Pending: {remaining}"
            )

        logger.info("Publishing completed: %s", dataset)


def main():
    parser = argparse.ArgumentParser(
        description="DataNexus Kafka Producer"
    )

    parser.add_argument(
        "--dataset",
        choices=["all", *DATASETS.keys()],
        default="stocks"
    )

    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--delay", type=float, default=0)

    args = parser.parse_args()

    if args.limit is not None and args.limit <= 0:
        parser.error("--limit must be positive")

    if args.delay < 0:
        parser.error("--delay cannot be negative")

    producer = DataNexusProducer()

    datasets = (
        list(DATASETS.keys())
        if args.dataset == "all"
        else [args.dataset]
    )

    for dataset in datasets:
        producer.publish_dataset(
            dataset,
            limit=args.limit,
            delay=args.delay
        )

    logger.info(
        "Successfully delivered: %d",
        producer.delivered
    )

    logger.info("Failed messages: %d", producer.failed)


if __name__ == "__main__":
    main()
