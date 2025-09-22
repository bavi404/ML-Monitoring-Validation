from __future__ import annotations

from typing import Dict, List, Any

import pandas as pd


def validate_schema(df: pd.DataFrame, required: List[str]) -> List[str]:
    errors: List[str] = []
    for col in required:
        if col not in df.columns:
            errors.append(f"missing column: {col}")
    return errors


def validate_ranges(df: pd.DataFrame, bounds: Dict[str, Dict[str, float]]) -> List[str]:
    errors: List[str] = []
    for col, b in bounds.items():
        if col not in df.columns:
            continue
        s = df[col].dropna()
        if "min" in b and (s < b["min"]).any():
            errors.append(f"{col} below min {b['min']}")
        if "max" in b and (s > b["max"]).any():
            errors.append(f"{col} above max {b['max']}")
    return errors


