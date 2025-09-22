from __future__ import annotations

import asyncio
import json
import time
from typing import Any, Dict

import pandas as pd
from aiokafka import AIOKafkaConsumer

from .config import load_config
from .schema import FeatureRow
from .metrics import compute_numeric_stats
from .storage import post_metrics


async def consume_loop() -> None:
    cfg = load_config()
    consumer = AIOKafkaConsumer(
        cfg.endpoints.kafka_topic,
        bootstrap_servers=cfg.endpoints.kafka_bootstrap,
        enable_auto_commit=True,
        auto_offset_reset="earliest",
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
    )
    await consumer.start()
    try:
        async for msg in consumer:
            data: Dict[str, Any] = msg.value
            # validate schema
            FeatureRow.model_validate(data)
            df = pd.DataFrame([data])
            stats = compute_numeric_stats(df["feature_value"])  # example metric for demo
            ts = time.time()
            stats["last_seen"] = ts
            payload = [{"feature": data["feature_name"], "timestamp": ts, "stats": stats, "drift": {}}]
            post_metrics(payload)
    finally:
        await consumer.stop()


def main() -> None:
    asyncio.run(consume_loop())


if __name__ == "__main__":
    main()


