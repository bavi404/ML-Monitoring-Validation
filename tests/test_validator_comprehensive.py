import pytest
import pandas as pd
from src.feature_monitor.validator import validate_schema, validate_ranges


def test_validate_schema_missing_columns():
    """Test schema validation with missing required columns."""
    df = pd.DataFrame({
        'feature_value': [1, 2, 3],
        'category': ['A', 'B', 'C']
    })
    required = ['feature_value', 'category', 'timestamp']
    errors = validate_schema(df, required)
    
    assert len(errors) == 1
    assert "missing column: timestamp" in errors[0]


def test_validate_schema_all_present():
    """Test schema validation with all required columns present."""
    df = pd.DataFrame({
        'feature_value': [1, 2, 3],
        'category': ['A', 'B', 'C'],
        'timestamp': [1000, 2000, 3000]
    })
    required = ['feature_value', 'category', 'timestamp']
    errors = validate_schema(df, required)
    
    assert len(errors) == 0


def test_validate_ranges_within_bounds():
    """Test range validation with values within bounds."""
    df = pd.DataFrame({
        'feature_value': [10, 20, 30, 40, 50]
    })
    bounds = {
        'feature_value': {'min': 0, 'max': 100}
    }
    errors = validate_ranges(df, bounds)
    
    assert len(errors) == 0


def test_validate_ranges_out_of_bounds():
    """Test range validation with values out of bounds."""
    df = pd.DataFrame({
        'feature_value': [10, 20, 150, 40, 50]  # 150 is out of bounds
    })
    bounds = {
        'feature_value': {'min': 0, 'max': 100}
    }
    errors = validate_ranges(df, bounds)
    
    assert len(errors) == 1
    assert "feature_value above max 100" in errors[0]


def test_validate_ranges_below_min():
    """Test range validation with values below minimum."""
    df = pd.DataFrame({
        'feature_value': [-10, 20, 30, 40, 50]  # -10 is below min
    })
    bounds = {
        'feature_value': {'min': 0, 'max': 100}
    }
    errors = validate_ranges(df, bounds)
    
    assert len(errors) == 1
    assert "feature_value below min 0" in errors[0]


def test_validate_ranges_missing_column():
    """Test range validation with missing column."""
    df = pd.DataFrame({
        'other_column': [1, 2, 3]
    })
    bounds = {
        'feature_value': {'min': 0, 'max': 100}
    }
    errors = validate_ranges(df, bounds)
    
    assert len(errors) == 0  # No errors for missing columns


def test_validate_ranges_nan_values():
    """Test range validation with NaN values (should be ignored)."""
    df = pd.DataFrame({
        'feature_value': [10, 20, float('nan'), 40, 50]
    })
    bounds = {
        'feature_value': {'min': 0, 'max': 100}
    }
    errors = validate_ranges(df, bounds)
    
    assert len(errors) == 0  # NaN values should be ignored


def test_validate_ranges_only_min():
    """Test range validation with only minimum bound."""
    df = pd.DataFrame({
        'feature_value': [10, 20, 30, 40, 50]
    })
    bounds = {
        'feature_value': {'min': 25}  # Only min, no max
    }
    errors = validate_ranges(df, bounds)
    
    assert len(errors) == 2  # 10 and 20 are below min
    assert all("below min 25" in error for error in errors)


def test_validate_ranges_only_max():
    """Test range validation with only maximum bound."""
    df = pd.DataFrame({
        'feature_value': [10, 20, 30, 40, 50]
    })
    bounds = {
        'feature_value': {'max': 35}  # Only max, no min
    }
    errors = validate_ranges(df, bounds)
    
    assert len(errors) == 2  # 40 and 50 are above max
    assert all("above max 35" in error for error in errors)
