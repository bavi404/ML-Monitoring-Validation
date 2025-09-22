from __future__ import annotations

import time
from typing import Dict, Optional

from prometheus_client import Counter, Gauge, Histogram


REQUEST_LATENCY = Histogram(
    "feature_monitor_request_latency_seconds",
    "Latency of validation and drift checks",
    buckets=(0.05, 0.1, 0.25, 0.5, 1, 2, 5),
)

EVENTS_CONSUMED = Counter(
    "feature_monitor_events_consumed_total",
    "Number of streaming events consumed",
    ["topic"],
)

VALIDATION_FAILURES = Counter(
    "feature_monitor_validation_failures_total",
    "Total number of expectation failures",
    ["expectation", "column"],
)

DRIFT_FLAGS = Counter(
    "feature_monitor_drift_flags_total",
    "Number of drift flags raised",
    ["method"],
)

FEATURE_STATS_GAUGES: Dict[str, Gauge] = {}


def get_feature_gauge(metric_name: str, description: str, label: Optional[str] = None) -> Gauge:
    key = f"{metric_name}:{label or ''}"
    if key not in FEATURE_STATS_GAUGES:
        FEATURE_STATS_GAUGES[key] = Gauge(metric_name, description, ["feature"])
    return FEATURE_STATS_GAUGES[key]


class timed:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        elapsed = time.perf_counter() - self.start
        REQUEST_LATENCY.observe(elapsed)
        return False


