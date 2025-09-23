import pytest
import pandas as pd
import numpy as np
from src.feature_monitor.metrics import compute_metrics, compute_numeric_stats


def test_compute_metrics_basic():
    """Test basic metrics computation."""
    df = pd.DataFrame({
        'feature_value': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    })
    metrics = compute_metrics(df, 'feature_value')
    
    assert metrics['count'] == 10
    assert metrics['nulls'] == 0
    assert metrics['mean'] == 5.5
    assert metrics['min'] == 1.0
    assert metrics['max'] == 10.0
    assert metrics['p50'] == 5.5
    assert metrics['std'] > 0


def test_compute_metrics_with_nulls():
    """Test metrics computation with null values."""
    df = pd.DataFrame({
        'feature_value': [1, 2, np.nan, 4, 5, np.nan, 7, 8, 9, 10]
    })
    metrics = compute_metrics(df, 'feature_value')
    
    assert metrics['count'] == 8
    assert metrics['nulls'] == 2
    assert metrics['mean'] == 5.5  # Mean of non-null values


def test_compute_metrics_empty():
    """Test metrics computation with empty series."""
    df = pd.DataFrame({
        'feature_value': [np.nan, np.nan]
    })
    metrics = compute_metrics(df, 'feature_value')
    
    assert metrics['count'] == 0
    assert metrics['nulls'] == 2
    assert metrics['mean'] == 0.0
    assert metrics['std'] == 0.0
    assert metrics['min'] == 0.0
    assert metrics['max'] == 0.0


def test_compute_metrics_single_value():
    """Test metrics computation with single value."""
    df = pd.DataFrame({
        'feature_value': [42.0]
    })
    metrics = compute_metrics(df, 'feature_value')
    
    assert metrics['count'] == 1
    assert metrics['nulls'] == 0
    assert metrics['mean'] == 42.0
    assert metrics['std'] == 0.0  # Single value has no std
    assert metrics['min'] == 42.0
    assert metrics['max'] == 42.0
    assert metrics['p50'] == 42.0


def test_compute_numeric_stats_legacy():
    """Test legacy compute_numeric_stats function."""
    series = pd.Series([1, 2, 3, 4, 5, np.nan, 6, 7, 8, 9, 10])
    stats = compute_numeric_stats(series)
    
    assert stats['count'] == 10
    assert stats['nulls'] == 1
    assert stats['mean'] == 5.5
    assert stats['std'] > 0
    assert stats['min'] == 1.0
    assert stats['max'] == 10.0
