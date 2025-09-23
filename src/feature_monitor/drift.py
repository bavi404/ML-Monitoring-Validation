from __future__ import annotations

"""
Drift detection utilities:
- PSI (Population Stability Index) for numeric
- KS (two-sample Kolmogorov–Smirnov) for numeric
- Chi-square and Jensen-Shannon for categorical
"""

from typing import Tuple, Dict

import numpy as np
import pandas as pd
from scipy import stats


def psi(expected: np.ndarray, actual: np.ndarray, buckets: int = 10) -> float:
    """Calculate Population Stability Index between expected and actual distributions."""
    expected = expected[~np.isnan(expected)]
    actual = actual[~np.isnan(actual)]
    if len(expected) == 0 or len(actual) == 0:
        return 0.0
    quantiles = np.linspace(0, 1, buckets + 1)
    edges = np.unique(np.quantile(expected, quantiles))
    if len(edges) < 2:
        return 0.0
    expected_hist, _ = np.histogram(expected, bins=edges)
    actual_hist, _ = np.histogram(actual, bins=edges)
    expected_pct = expected_hist / max(expected_hist.sum(), 1)
    actual_pct = actual_hist / max(actual_hist.sum(), 1)
    expected_pct = np.clip(expected_pct, 1e-6, None)
    actual_pct = np.clip(actual_pct, 1e-6, None)
    return float(np.sum((expected_pct - actual_pct) * np.log(expected_pct / actual_pct)))


def ks_test(expected: np.ndarray, actual: np.ndarray) -> Tuple[float, float]:
    """Perform two-sample Kolmogorov-Smirnov test."""
    expected = expected[~np.isnan(expected)]
    actual = actual[~np.isnan(actual)]
    if len(expected) == 0 or len(actual) == 0:
        return 0.0, 1.0
    stat, pvalue = stats.ks_2samp(expected, actual, alternative="two-sided", mode="auto")
    return float(stat), float(pvalue)


def categorical_chi2(expected_counts: Dict[str, int], actual_counts: Dict[str, int]) -> Tuple[float, float]:
    """Perform chi-square test for categorical data."""
    all_categories = sorted(set(expected_counts.keys()) | set(actual_counts.keys()))
    if not all_categories:
        return 0.0, 1.0
    
    expected_vec = np.array([expected_counts.get(cat, 0) for cat in all_categories])
    actual_vec = np.array([actual_counts.get(cat, 0) for cat in all_categories])
    
    if expected_vec.sum() == 0 or actual_vec.sum() == 0:
        return 0.0, 1.0
    
    table = np.vstack([expected_vec, actual_vec])
    chi2, p, _, _ = stats.chi2_contingency(table)
    return float(chi2), float(p)


# Legacy functions for backward compatibility
def ks_test_numeric(ref: pd.Series, cur: pd.Series) -> Tuple[float, float]:
    """Legacy function for backward compatibility."""
    return ks_test(ref.values, cur.values)


def psi_legacy(ref: pd.Series, cur: pd.Series, bins: int = 10) -> float:
    """Legacy function for backward compatibility."""
    return psi(ref.values, cur.values, bins)


def chi2_categorical(ref: pd.Series, cur: pd.Series) -> Tuple[float, float]:
    """Legacy function for backward compatibility."""
    ref_counts = ref.value_counts().to_dict()
    cur_counts = cur.value_counts().to_dict()
    return categorical_chi2(ref_counts, cur_counts)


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


