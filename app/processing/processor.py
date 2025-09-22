from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

import pandas as pd

from app.clients.metrics_client import post_metrics, post_alert
from app.validation.validator import Validator


class Processor:
    def __init__(self):
        self.validator = Validator()

    def process_batch(self, df: pd.DataFrame, reference_df: Optional[pd.DataFrame] = None) -> None:
        self.validator.validate_batch(df, reference_df)
        ts = time.time()
        batch: List[Dict[str, Any]] = []
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                series = df[col]
                stats = {
                    "count": int(series.count()),
                    "mean": float(series.dropna().mean()) if series.count() > 0 else 0.0,
                    "std": float(series.dropna().std()) if series.count() > 1 else 0.0,
                    "min": float(series.min()) if series.count() > 0 else 0.0,
                    "p50": float(series.quantile(0.5)) if series.count() > 0 else 0.0,
                    "p95": float(series.quantile(0.95)) if series.count() > 0 else 0.0,
                    "max": float(series.max()) if series.count() > 0 else 0.0,
                    "last_seen": ts,
                }
                batch.append({"feature": col, "timestamp": ts, "stats": stats, "drift": {}})
        if batch:
            post_metrics(batch)


