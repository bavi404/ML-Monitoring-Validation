from __future__ import annotations

import json
import os
import random
import math
import time
from typing import Dict

from confluent_kafka import Producer

from app.config import load_config
from app.utils.logging import get_logger


logger = get_logger(__name__)


def get_producer() -> Producer:
    cfg = load_config()
    conf = {"bootstrap.servers": cfg.streaming.kafka.bootstrap_servers}
    return Producer(conf)


def generate_record(t: float) -> Dict:
    # simple numeric feature distribution with slight drift over time
    base = 50 + 10 * (1 + 0.2 * math.sin(t / 60.0))
    return {
        "feature_name": "feature_value",
        "feature_value": float(random.gauss(base, 10.0)),
        "category": random.choice(["A", "B", "C"]),
        "timestamp": int(time.time()),
    }


def main() -> None:
    cfg = load_config()
    topic = cfg.streaming.kafka.topic
    producer = get_producer()
    logger.info("Seeding Kafka topic %s", topic)
    try:
        while True:
            rec = generate_record(time.time())
            producer.produce(topic, json.dumps(rec).encode("utf-8"))
            producer.poll(0)
            time.sleep(0.2)
    except KeyboardInterrupt:
        logger.info("Stopping seeder...")
    finally:
        producer.flush()


if __name__ == "__main__":
    main()


