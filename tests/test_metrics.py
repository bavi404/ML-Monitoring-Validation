import pytest
import pandas as pd
import numpy as np
from src.feature_monitor.metrics import compute_numeric_stats, histogram


def test_compute_numeric_stats():
    """Test numeric statistics computation."""
    series = pd.Series([1, 2, 3, 4, 5, np.nan, 6, 7, 8, 9, 10])
    stats = compute_numeric_stats(series)
    
    assert stats["count"] == 10
    assert stats["nulls"] == 1
    assert stats["mean"] == 5.5
    assert stats["std"] > 0
    assert stats["min"] == 1.0
    assert stats["max"] == 10.0


def test_compute_numeric_stats_empty():
    """Test numeric statistics with empty series."""
    series = pd.Series([np.nan, np.nan])
    stats = compute_numeric_stats(series)
    
    assert stats["count"] == 0
    assert stats["nulls"] == 2


def test_histogram():
    """Test histogram computation."""
    series = pd.Series([1, 2, 3, 4, 5])
    counts, edges = histogram(series, bins=3)
    
    assert len(counts) == 3
    assert len(edges) == 4
    assert counts.sum() == 5
