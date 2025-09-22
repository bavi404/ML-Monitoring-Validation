from __future__ import annotations

from typing import Dict, Any, Tuple

import numpy as np
import pandas as pd


def compute_numeric_stats(series: pd.Series) -> Dict[str, Any]:
    s = series.dropna()
    if s.empty:
        return {"count": 0, "nulls": int(series.isnull().sum())}
    return {
        "count": int(s.count()),
        "nulls": int(series.isnull().sum()),
        "mean": float(s.mean()),
        "std": float(s.std(ddof=1)) if s.count() > 1 else 0.0,
        "min": float(s.min()),
        "p50": float(s.quantile(0.5)),
        "p95": float(s.quantile(0.95)),
        "max": float(s.max()),
    }


def histogram(series: pd.Series, bins: int = 20) -> Tuple[np.ndarray, np.ndarray]:
    s = series.dropna()
    if s.empty:
        return np.array([]), np.array([])
    counts, edges = np.histogram(s, bins=bins)
    return counts, edges


