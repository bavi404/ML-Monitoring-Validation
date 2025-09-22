import pandas as pd

from app.validation.validator import Validator


def test_validator_runs_and_updates_stats(tmp_path, monkeypatch):
    # ensure alerts go to temp file
    alerts_file = tmp_path / "alerts.jsonl"
    monkeypatch.setenv("ALERTS_FILE", str(alerts_file))

    df_ref = pd.DataFrame({"feature_value": [1.0, 2.0, 3.0, 4.0]})
    df_cur = pd.DataFrame({"feature_value": [10.0, 20.0, 30.0, 40.0]})
    v = Validator()
    v.validate_batch(df_cur, reference_df=df_ref)
    stats = v.store.get_feature_stats()
    assert any(s.feature == "feature_value" for s in stats)


