import pytest
import numpy as np
from src.feature_monitor.drift import psi


def test_psi_no_drift():
    """Test PSI with identical distributions."""
    expected = np.random.normal(50, 10, 1000)
    actual = np.random.normal(50, 10, 1000)
    psi_value = psi(expected, actual)
    assert psi_value >= 0
    assert psi_value < 0.1  # Should be very low for identical distributions


def test_psi_significant_drift():
    """Test PSI with significantly different distributions."""
    expected = np.random.normal(50, 10, 1000)
    actual = np.random.normal(70, 15, 1000)  # Different mean and std
    psi_value = psi(expected, actual)
    assert psi_value > 0.2  # Should detect significant drift


def test_psi_empty_arrays():
    """Test PSI with empty arrays."""
    expected = np.array([])
    actual = np.array([])
    psi_value = psi(expected, actual)
    assert psi_value == 0.0


def test_psi_nan_values():
    """Test PSI with NaN values."""
    expected = np.array([1, 2, np.nan, 4, 5])
    actual = np.array([1, 2, 3, np.nan, 5])
    psi_value = psi(expected, actual)
    assert psi_value >= 0


def test_psi_different_buckets():
    """Test PSI with different bucket counts."""
    expected = np.random.normal(50, 10, 1000)
    actual = np.random.normal(50, 10, 1000)
    
    psi_5 = psi(expected, actual, buckets=5)
    psi_20 = psi(expected, actual, buckets=20)
    
    assert psi_5 >= 0
    assert psi_20 >= 0
    # Different bucket counts should give different but reasonable values
    assert abs(psi_5 - psi_20) < 1.0
