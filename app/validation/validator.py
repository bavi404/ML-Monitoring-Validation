from __future__ import annotations

import time
from typing import Dict, Any, List, Optional

import pandas as pd

from app.config import Config, load_config
from app.monitoring.alerting import Alerter
from app.monitoring.metrics import DRIFT_FLAGS, VALIDATION_FAILURES, get_feature_gauge, timed
from app.monitoring.store import InMemoryStore, FeatureStat, AlertRecord
from app.validation.drift import ks_test_numeric, chi2_test_categorical, psi, summarize_numeric
from app.validation.expectations import evaluate_expectations


class Validator:
    def __init__(self, cfg: Optional[Config] = None, store: Optional[InMemoryStore] = None):
        self.cfg = cfg or load_config()
        self.store = store or InMemoryStore()
        self.alerter = Alerter(self.cfg.alerts)

    def validate_batch(self, df: pd.DataFrame, reference_df: Optional[pd.DataFrame] = None) -> None:
        with timed():
            # Expectations
            results = evaluate_expectations(df, self.cfg.validation.expectations)
            for r in results:
                if not r.success:
                    VALIDATION_FAILURES.labels(expectation=r.name, column=r.column).inc()
                    self._alert("Expectation Failure", f"{r.name} failed on {r.column}: {r.details}")

            # Drift detection numeric columns
            if reference_df is not None:
                for col in df.columns:
                    if pd.api.types.is_numeric_dtype(df[col]):
                        stat, p = ks_test_numeric(reference_df[col], df[col])
                        if p <= self.cfg.validation.drift.p_value_threshold:
                            DRIFT_FLAGS.labels(method="ks").inc()
                            self._alert("Drift Detected (KS)", f"{col} p={p:.4g} stat={stat:.4g}")
                        psi_val = psi(reference_df[col], df[col])
                        if psi_val > 0.2:  # moderate drift
                            DRIFT_FLAGS.labels(method="psi").inc()
                            self._alert("Drift Detected (PSI)", f"{col} psi={psi_val:.3f}")
                    else:
                        # Categorical
                        chi2, p = chi2_test_categorical(reference_df[col].astype(str), df[col].astype(str))
                        if p <= self.cfg.validation.drift.p_value_threshold:
                            DRIFT_FLAGS.labels(method="chi2").inc()
                            self._alert("Drift Detected (Chi2)", f"{col} p={p:.4g} chi2={chi2:.4g}")

            # Stats summary and gauges
            now = time.time()
            for col in df.columns:
                if pd.api.types.is_numeric_dtype(df[col]):
                    summary = summarize_numeric(df[col])
                    stat = FeatureStat(
                        feature=col,
                        count=int(summary.get("count", 0)),
                        mean=summary.get("mean"),
                        std=summary.get("std"),
                        p50=summary.get("p50"),
                        p95=summary.get("p95"),
                        last_updated=now,
                    )
                    self.store.upsert_feature_stat(stat)
                    g_mean = get_feature_gauge("feature_monitor_feature_mean", "Feature mean", label="feature")
                    g_mean.labels(feature=col).set(stat.mean or 0.0)
                    g_std = get_feature_gauge("feature_monitor_feature_std", "Feature std", label="feature")
                    g_std.labels(feature=col).set(stat.std or 0.0)
                    g_p50 = get_feature_gauge("feature_monitor_feature_p50", "Feature p50", label="feature")
                    g_p50.labels(feature=col).set(stat.p50 or 0.0)
                    g_p95 = get_feature_gauge("feature_monitor_feature_p95", "Feature p95", label="feature")
                    g_p95.labels(feature=col).set(stat.p95 or 0.0)

    def validate_record(self, record: Dict[str, Any]) -> List[str]:
        # Basic schema: infer from expectations range and not_null types
        schema: Dict[str, str] = {}
        ranges: Dict[str, Dict[str, float]] = {}
        for exp in self.cfg.validation.expectations:
            if exp.type in {"not_null", "range"}:
                schema[exp.column] = schema.get(exp.column, "float")
            if exp.type == "range" and exp.params:
                ranges[exp.column] = {
                    k: float(v) for k, v in exp.params.items() if k in {"min", "max"}
                }
        # minimal checks
        errors: List[str] = []
        for field, _ in schema.items():
            if field not in record:
                errors.append(f"missing field: {field}")
        for field, bounds in ranges.items():
            val = record.get(field)
            if val is None:
                continue
            if "min" in bounds and val < bounds["min"]:
                errors.append(f"{field} below min {bounds['min']}")
            if "max" in bounds and val > bounds["max"]:
                errors.append(f"{field} above max {bounds['max']}")
        return errors

    def _alert(self, subject: str, message: str) -> None:
        self.alerter.send(subject, message)
        self.store.add_alert(AlertRecord(level="warning", subject=subject, message=message, timestamp=time.time()))


