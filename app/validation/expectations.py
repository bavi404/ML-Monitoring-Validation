from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.config import ValidationExpectation


@dataclass
class ExpectationResult:
    name: str
    column: str
    success: bool
    details: str | None = None


def evaluate_expectation(df, exp: ValidationExpectation) -> ExpectationResult:
    # df is a pandas DataFrame
    col = exp.column
    if exp.type == "not_null":
        success = df[col].notnull().all()
        details = None if success else f"nulls present in {col}"
        return ExpectationResult(exp.name, col, bool(success), details)
    if exp.type == "range":
        params = exp.params or {}
        min_v = params.get("min")
        max_v = params.get("max")
        series = df[col].dropna()
        ok = True
        if min_v is not None:
            ok = ok and (series >= min_v).all()
        if max_v is not None:
            ok = ok and (series <= max_v).all()
        details = None if ok else f"{col} out of range [{min_v}, {max_v}]"
        return ExpectationResult(exp.name, col, bool(ok), details)
    if exp.type == "allowed_values":
        params = exp.params or {}
        allowed = set(params.get("values", []))
        missing = set(df[col].dropna().unique()) - allowed
        ok = len(missing) == 0
        details = None if ok else f"unexpected values in {col}: {sorted(missing)}"
        return ExpectationResult(exp.name, col, bool(ok), details)
    # default pass-through
    return ExpectationResult(exp.name, col, True, None)


def evaluate_expectations(df, expectations: List[ValidationExpectation]) -> List[ExpectationResult]:
    return [evaluate_expectation(df, e) for e in expectations]


