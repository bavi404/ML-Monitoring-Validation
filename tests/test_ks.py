import pytest
import numpy as np
from src.feature_monitor.drift import ks_test


def test_ks_no_drift():
    """Test KS test with identical distributions."""
    expected = np.random.normal(50, 10, 1000)
    actual = np.random.normal(50, 10, 1000)
    stat, pvalue = ks_test(expected, actual)
    assert stat >= 0
    assert 0 <= pvalue <= 1
    assert pvalue > 0.05  # Should not reject null hypothesis


def test_ks_significant_drift():
    """Test KS test with significantly different distributions."""
    expected = np.random.normal(50, 10, 1000)
    actual = np.random.normal(70, 15, 1000)  # Different mean and std
    stat, pvalue = ks_test(expected, actual)
    assert stat > 0
    assert pvalue < 0.01  # Should reject null hypothesis


def test_ks_empty_arrays():
    """Test KS test with empty arrays."""
    expected = np.array([])
    actual = np.array([])
    stat, pvalue = ks_test(expected, actual)
    assert stat == 0.0
    assert pvalue == 1.0


def test_ks_nan_values():
    """Test KS test with NaN values."""
    expected = np.array([1, 2, np.nan, 4, 5])
    actual = np.array([1, 2, 3, np.nan, 5])
    stat, pvalue = ks_test(expected, actual)
    assert stat >= 0
    assert 0 <= pvalue <= 1


def test_ks_same_distribution():
    """Test KS test with same distribution (should have high p-value)."""
    np.random.seed(42)
    data = np.random.normal(50, 10, 1000)
    stat, pvalue = ks_test(data, data)
    assert stat == 0.0  # Identical distributions
    assert pvalue == 1.0  # Perfect match
