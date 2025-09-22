from __future__ import annotations

import json
import os
import time
from typing import Callable, Dict, Any

from confluent_kafka import Consumer

from app.config import load_config
from app.monitoring.metrics import EVENTS_CONSUMED
from app.validation.record_schema import FeatureRecord
from app.utils.logging import get_logger


logger = get_logger(__name__)


def create_consumer() -> Consumer:
    cfg = load_config()
    consumer_conf = {
        "bootstrap.servers": cfg.streaming.kafka.bootstrap_servers,
        "group.id": cfg.streaming.kafka.group_id,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": True,
    }
    consumer = Consumer(consumer_conf)
    consumer.subscribe([cfg.streaming.kafka.topic])
    logger.info("Subscribed to Kafka topic %s", cfg.streaming.kafka.topic)
    return consumer


def run_consumer(process_record: Callable[[Dict[str, Any]], None]) -> None:
    consumer = create_consumer()
    topic = load_config().streaming.kafka.topic
    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():  # type: ignore[attr-defined]
                logger.error("Kafka error: %s", msg.error())
                continue
            try:
                data = json.loads(msg.value().decode("utf-8"))
                # schema validation
                FeatureRecord.model_validate(data)
                process_record(data)
                EVENTS_CONSUMED.labels(topic=topic).inc()
            except Exception as exc:  # noqa: BLE001
                logger.exception("Failed to process message: %s", exc)
    except KeyboardInterrupt:
        logger.info("Kafka consumer interrupted, closing...")
    finally:
        consumer.close()


