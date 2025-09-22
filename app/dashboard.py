from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import requests
import streamlit as st

from app.config import load_config


st.set_page_config(page_title="Feature Monitor", layout="wide")
cfg = load_config()

PROM_URL = os.getenv("PROMETHEUS_URL", "http://localhost:9090")
ALERTS_FILE = os.getenv("ALERTS_FILE", "data/alerts.jsonl")


@st.cache_data(ttl=5)
def prom_query(metric: str) -> List[Dict[str, Any]]:
    resp = requests.get(f"{PROM_URL}/api/v1/query", params={"query": metric}, timeout=5)
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") != "success":
        return []
    return data.get("data", {}).get("result", [])


def load_alerts(limit: int = 200) -> pd.DataFrame:
    path = Path(ALERTS_FILE)
    if not path.exists():
        return pd.DataFrame(columns=["timestamp", "level", "subject", "message"]).astype(
            {"timestamp": float}
        )
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            try:
                records.append(json.loads(line))
            except Exception:
                continue
    df = pd.DataFrame(records)
    if "timestamp" in df.columns:
        df = df.sort_values("timestamp", ascending=False).head(limit)
    return df


def section_overview():
    st.header("Feature Overview")
    cols = st.columns(4)

    # Events consumed by topic
    events = prom_query("feature_monitor_events_consumed_total")
    events_count = sum(float(s.get("value", [0, 0])[1]) for s in events)
    cols[0].metric("Events Consumed", f"{int(events_count):,}")

    # Validation failures
    vf = prom_query("sum(feature_monitor_validation_failures_total)")
    vf_count = sum(float(s.get("value", [0, 0])[1]) for s in vf)
    cols[1].metric("Validation Failures", f"{int(vf_count):,}")

    # Drift flags
    df = prom_query("sum(feature_monitor_drift_flags_total)")
    df_count = sum(float(s.get("value", [0, 0])[1]) for s in df)
    cols[2].metric("Drift Flags", f"{int(df_count):,}")

    # Distinct features monitored (from mean gauge)
    means = prom_query("feature_monitor_feature_mean")
    features = sorted({m["metric"].get("feature") for m in means})
    cols[3].metric("Features", f"{len(features)}")

    st.subheader("Feature Stats (instant)")
    rows = []
    # build a dict by feature gathering mean/std/p50/p95
    metric_map = {
        "mean": "feature_monitor_feature_mean",
        "std": "feature_monitor_feature_std",
        "p50": "feature_monitor_feature_p50",
        "p95": "feature_monitor_feature_p95",
    }
    values: Dict[str, Dict[str, float]] = {}
    for k, metric in metric_map.items():
        for s in prom_query(metric):
            feat = s["metric"].get("feature", "")
            val = float(s.get("value", [0, 0])[1])
            values.setdefault(feat, {})[k] = val
    for feat, stats in sorted(values.items()):
        rows.append({"feature": feat, **stats})
    if rows:
        st.dataframe(pd.DataFrame(rows).set_index("feature"))
    else:
        st.info("No feature gauges reported yet.")


def section_alerts():
    st.header("Recent Alerts")
    df = load_alerts()
    if df.empty:
        st.info("No alerts yet.")
        return
    df_display = df.copy()
    df_display["time"] = pd.to_datetime(df_display["timestamp"], unit="s")
    st.dataframe(df_display[["time", "level", "subject", "message"]])


def section_drift():
    st.header("Drift Signals (instant)")
    col1, col2 = st.columns(2)
    ks = prom_query("feature_monitor_drift_flags_total{method=\"ks\"}")
    psi = prom_query("feature_monitor_drift_flags_total{method=\"psi\"}")
    chi2 = prom_query("feature_monitor_drift_flags_total{method=\"chi2\"}")
    col1.metric("KS Flags", f"{sum(float(s['value'][1]) for s in ks):.0f}")
    col1.metric("PSI Flags", f"{sum(float(s['value'][1]) for s in psi):.0f}")
    col2.metric("Chi2 Flags", f"{sum(float(s['value'][1]) for s in chi2):.0f}")


def main():
    st.title("ML Feature Store Monitoring")
    tab = st.sidebar.radio("Sections", ["Overview", "Alerts", "Drift"])
    st.sidebar.markdown(f"Prometheus: {PROM_URL}")
    st.sidebar.markdown(f"Alerts file: {ALERTS_FILE}")

    if tab == "Overview":
        section_overview()
    elif tab == "Alerts":
        section_alerts()
    else:
        section_drift()


if __name__ == "__main__":
    main()


