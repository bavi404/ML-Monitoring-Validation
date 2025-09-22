from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any, Dict, List, Optional

from app.metrics_store.db import get_conn, latest_metrics, timeseries, recent_alerts


app = FastAPI(title="Feature Monitor API")
conn = get_conn()


@app.get("/metrics/latest")
def metrics_latest():
    data = latest_metrics(conn)
    return [
        {"feature": f, "timestamp": ts, "stats": s, "drift": d}
        for f, ts, s, d in data
    ]


@app.get("/metrics/{feature}")
def metrics_feature(feature: str, limit: int = 200):
    data = timeseries(conn, feature, limit)
    return [
        {"timestamp": ts, "stats": s, "drift": d}
        for ts, s, d in data
    ]


@app.get("/alerts")
def alerts(limit: int = 100):
    rows = recent_alerts(conn, limit)
    return [
        {"timestamp": ts, "level": level, "subject": subject, "message": message}
        for ts, level, subject, message in rows
    ]


