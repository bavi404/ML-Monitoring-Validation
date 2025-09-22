import pandas as pd

from app.config import ValidationExpectation
from app.validation.expectations import evaluate_expectations


def test_not_null_and_range():
    df = pd.DataFrame({"x": [1, 2, 3, 4], "y": [10.0, 20.0, None, 40.0]})
    exps = [
        ValidationExpectation(name="x_not_null", column="x", type="not_null"),
        ValidationExpectation(
            name="y_range", column="y", type="range", params={"min": 0.0, "max": 30.0}
        ),
    ]
    results = evaluate_expectations(df, exps)
    by_name = {r.name: r for r in results}
    assert by_name["x_not_null"].success is True
    assert by_name["y_range"].success is False


def test_allowed_values():
    df = pd.DataFrame({"cat": ["A", "B", "C", "A"]})
    exp = ValidationExpectation(name="cat_allowed", column="cat", type="allowed_values", params={"values": ["A", "B"]})
    res = evaluate_expectations(df, [exp])[0]
    assert res.success is False and "C" in (res.details or "")


