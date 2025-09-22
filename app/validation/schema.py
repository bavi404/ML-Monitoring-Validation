from __future__ import annotations

from typing import Any, Dict, List, Optional


def type_check(record: Dict[str, Any], schema: Dict[str, str]) -> List[str]:
    errors: List[str] = []
    type_map = {
        "int": int,
        "float": (int, float),
        "str": str,
        "bool": bool,
    }
    for field, expected in schema.items():
        if field not in record:
            errors.append(f"missing field: {field}")
            continue
        py_type = type_map.get(expected)
        if py_type is None:
            continue
        if not isinstance(record[field], py_type):
            errors.append(f"type mismatch: {field} expected {expected}")
    return errors


def range_check(record: Dict[str, Any], ranges: Dict[str, Dict[str, float]]) -> List[str]:
    errors: List[str] = []
    for field, bounds in ranges.items():
        val = record.get(field)
        if val is None:
            continue
        min_v = bounds.get("min")
        max_v = bounds.get("max")
        if min_v is not None and val < min_v:
            errors.append(f"range underflow: {field} < {min_v}")
        if max_v is not None and val > max_v:
            errors.append(f"range overflow: {field} > {max_v}")
    return errors


def allowed_categories_check(record: Dict[str, Any], allowed: Dict[str, List[Any]]) -> List[str]:
    errors: List[str] = []
    for field, allowed_vals in allowed.items():
        val = record.get(field)
        if val is None:
            continue
        if val not in allowed_vals:
            errors.append(f"invalid category: {field}={val}")
    return errors


