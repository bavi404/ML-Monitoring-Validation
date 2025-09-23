from __future__ import annotations

import time
from typing import Any, Dict, List
from datetime import datetime


def is_stale(last_seen_ts: datetime, threshold_seconds: int) -> bool:
    """Check if a feature is stale based on last seen timestamp."""
    current_time = datetime.now()
    time_diff = (current_time - last_seen_ts).total_seconds()
    return time_diff > threshold_seconds


def parse_timestamp(ts: Any) -> float:
    """Parse timestamp from various formats to Unix timestamp."""
    if isinstance(ts, (int, float)):
        return float(ts)
    if isinstance(ts, str):
        try:
            return float(ts)
        except ValueError:
            # Try parsing ISO format
            dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
            return dt.timestamp()
    raise ValueError(f"Cannot parse timestamp: {ts}")


def bucket_numeric(series, bins: int = 10) -> List[float]:
    """Create numeric buckets for histogram analysis."""
    import numpy as np
    return np.linspace(series.min(), series.max(), bins + 1).tolist()


def format_metric_value(value: float, precision: int = 4) -> str:
    """Format metric value for display."""
    return f"{value:.{precision}f}"


def get_current_timestamp() -> float:
    """Get current Unix timestamp."""
    return time.time()
