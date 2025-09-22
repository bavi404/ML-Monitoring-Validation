from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd
from scipy import stats


def ks_test_numeric(ref: pd.Series, cur: pd.Series) -> Tuple[float, float]:
    ref = ref.dropna()
    cur = cur.dropna()
    if len(ref) == 0 or len(cur) == 0:
        return 0.0, 1.0
    stat, pvalue = stats.ks_2samp(ref, cur, alternative="two-sided", mode="auto")
    return float(stat), float(pvalue)


def chi2_test_categorical(ref: pd.Series, cur: pd.Series) -> Tuple[float, float]:
    ref_counts = ref.value_counts()
    cur_counts = cur.value_counts()
    all_cats = sorted(set(ref_counts.index).union(set(cur_counts.index)))
    ref_vec = np.array([ref_counts.get(c, 0) for c in all_cats])
    cur_vec = np.array([cur_counts.get(c, 0) for c in all_cats])
    if ref_vec.sum() == 0 or cur_vec.sum() == 0:
        return 0.0, 1.0
    table = np.vstack([ref_vec, cur_vec])
    chi2, p, _, _ = stats.chi2_contingency(table)
    return float(chi2), float(p)


def psi(ref: pd.Series, cur: pd.Series, bins: int = 10) -> float:
    ref = ref.dropna()
    cur = cur.dropna()
    if len(ref) == 0 or len(cur) == 0:
        return 0.0
    quantiles = np.linspace(0, 1, bins + 1)
    edges = np.unique(np.quantile(ref, quantiles))
    # ensure at least 2 edges
    if len(edges) < 2:
        return 0.0
    ref_hist, _ = np.histogram(ref, bins=edges)
    cur_hist, _ = np.histogram(cur, bins=edges)
    ref_pct = ref_hist / max(ref_hist.sum(), 1)
    cur_pct = cur_hist / max(cur_hist.sum(), 1)
    ref_pct = np.clip(ref_pct, 1e-6, None)
    cur_pct = np.clip(cur_pct, 1e-6, None)
    psi_vals = (ref_pct - cur_pct) * np.log(ref_pct / cur_pct)
    return float(np.sum(psi_vals))


def summarize_numeric(series: pd.Series) -> Dict[str, float]:
    s = series.dropna()
    if s.empty:
        return {"count": 0}
    return {
        "count": float(s.count()),
        "mean": float(s.mean()),
        "std": float(s.std(ddof=1)) if s.count() > 1 else 0.0,
        "min": float(s.min()),
        "p50": float(s.quantile(0.5)),
        "p95": float(s.quantile(0.95)),
        "max": float(s.max()),
        "null_rate": float(1.0 - s.count() / len(series)) if len(series) > 0 else 0.0,
    }


