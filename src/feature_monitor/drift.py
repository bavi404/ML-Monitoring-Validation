from __future__ import annotations

"""
Drift detection utilities:
- PSI (Population Stability Index) for numeric
- KS (two-sample Kolmogorov–Smirnov) for numeric
- Chi-square and Jensen-Shannon for categorical
"""

from typing import Tuple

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


def psi(ref: pd.Series, cur: pd.Series, bins: int = 10) -> float:
    ref = ref.dropna()
    cur = cur.dropna()
    if len(ref) == 0 or len(cur) == 0:
        return 0.0
    quantiles = np.linspace(0, 1, bins + 1)
    edges = np.unique(np.quantile(ref, quantiles))
    if len(edges) < 2:
        return 0.0
    ref_hist, _ = np.histogram(ref, bins=edges)
    cur_hist, _ = np.histogram(cur, bins=edges)
    ref_pct = ref_hist / max(ref_hist.sum(), 1)
    cur_pct = cur_hist / max(cur_hist.sum(), 1)
    ref_pct = np.clip(ref_pct, 1e-6, None)
    cur_pct = np.clip(cur_pct, 1e-6, None)
    return float(np.sum((ref_pct - cur_pct) * np.log(ref_pct / cur_pct)))


def chi2_categorical(ref: pd.Series, cur: pd.Series) -> Tuple[float, float]:
    ref_counts = ref.value_counts()
    cur_counts = cur.value_counts()
    cats = sorted(set(ref_counts.index) | set(cur_counts.index))
    ref_vec = np.array([ref_counts.get(c, 0) for c in cats])
    cur_vec = np.array([cur_counts.get(c, 0) for c in cats])
    if ref_vec.sum() == 0 or cur_vec.sum() == 0:
        return 0.0, 1.0
    table = np.vstack([ref_vec, cur_vec])
    chi2, p, _, _ = stats.chi2_contingency(table)
    return float(chi2), float(p)


def jensen_shannon_categorical(ref: pd.Series, cur: pd.Series) -> float:
    ref_counts = ref.value_counts()
    cur_counts = cur.value_counts()
    cats = sorted(set(ref_counts.index) | set(cur_counts.index))
    p = np.array([ref_counts.get(c, 0) for c in cats], dtype=float)
    q = np.array([cur_counts.get(c, 0) for c in cats], dtype=float)
    if p.sum() == 0 or q.sum() == 0:
        return 0.0
    p /= p.sum()
    q /= q.sum()
    m = 0.5 * (p + q)
    def kl(a, b):
        a = np.clip(a, 1e-12, 1)
        b = np.clip(b, 1e-12, 1)
        return np.sum(a * np.log(a / b))
    js = 0.5 * kl(p, m) + 0.5 * kl(q, m)
    return float(np.sqrt(js))


