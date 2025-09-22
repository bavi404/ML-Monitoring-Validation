from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.metrics_store.db import get_conn, insert_metric, latest_metrics, timeseries, recent_alerts, insert_alert


app = FastAPI(title="Metrics Store API")
conn = get_conn()


class MetricIn(BaseModel):
    feature: str
    timestamp: float
    stats: Dict[str, Any]
    drift: Optional[Dict[str, Any]] = None


class AlertIn(BaseModel):
    timestamp: float = 0
    level: str
    subject: str
    message: str


@app.post("/metrics")
def post_metrics(payload: List[MetricIn]):
    for m in payload:
        insert_metric(conn, m.feature, m.timestamp, m.stats, m.drift)
    return {"status": "ok", "count": len(payload)}


@app.get("/metrics/latest")
def get_latest_metrics():
    data = latest_metrics(conn)
    return [
        {"feature": f, "timestamp": ts, "stats": s, "drift": d}
        for f, ts, s, d in data
    ]


@app.get("/metrics/{feature}")
def get_feature_timeseries(feature: str, limit: int = 200):
    data = timeseries(conn, feature, limit)
    return [
        {"timestamp": ts, "stats": s, "drift": d}
        for ts, s, d in data
    ]


@app.post("/alerts")
def post_alert(alert: AlertIn):
    ts = alert.timestamp or time.time()
    insert_alert(conn, ts, alert.level, alert.subject, alert.message)
    return {"status": "ok"}


@app.get("/alerts")
def get_alerts(limit: int = 100):
    rows = recent_alerts(conn, limit)
    return [
        {"timestamp": ts, "level": level, "subject": subject, "message": message}
        for ts, level, subject, message in rows
    ]


