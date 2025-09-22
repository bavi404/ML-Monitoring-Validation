from __future__ import annotations

import json
import os
import sqlite3
from typing import Any, Dict, List, Tuple

DB_PATH = os.getenv("METRICS_DB_PATH", "data/metrics.db")


def get_conn() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS metrics (feature TEXT, ts REAL, stats TEXT, drift TEXT)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_metrics_feature_ts ON metrics(feature, ts)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS alerts (ts REAL, level TEXT, subject TEXT, message TEXT)"
    )
    return conn


def insert_metric(conn: sqlite3.Connection, feature: str, ts: float, stats: Dict[str, Any], drift: Dict[str, Any] | None) -> None:
    conn.execute(
        "INSERT INTO metrics(feature, ts, stats, drift) VALUES (?, ?, ?, ?)",
        (feature, ts, json.dumps(stats), json.dumps(drift or {})),
    )
    conn.commit()


def latest_metrics(conn: sqlite3.Connection) -> List[Tuple[str, float, Dict[str, Any], Dict[str, Any]]]:
    cur = conn.execute(
        "SELECT feature, MAX(ts) as ts, stats, drift FROM metrics GROUP BY feature"
    )
    out = []
    for feature, ts, stats_json, drift_json in cur.fetchall():
        out.append((feature, ts, json.loads(stats_json), json.loads(drift_json)))
    return out


def timeseries(conn: sqlite3.Connection, feature: str, limit: int = 200) -> List[Tuple[float, Dict[str, Any], Dict[str, Any]]]:
    cur = conn.execute(
        "SELECT ts, stats, drift FROM metrics WHERE feature=? ORDER BY ts DESC LIMIT ?",
        (feature, limit),
    )
    out = []
    for ts, stats_json, drift_json in cur.fetchall():
        out.append((ts, json.loads(stats_json), json.loads(drift_json)))
    return out


def insert_alert(conn: sqlite3.Connection, ts: float, level: str, subject: str, message: str) -> None:
    conn.execute(
        "INSERT INTO alerts(ts, level, subject, message) VALUES (?, ?, ?, ?)",
        (ts, level, subject, message),
    )
    conn.commit()


def recent_alerts(conn: sqlite3.Connection, limit: int = 100) -> List[Tuple[float, str, str, str]]:
    cur = conn.execute("SELECT ts, level, subject, message FROM alerts ORDER BY ts DESC LIMIT ?", (limit,))
    return list(cur.fetchall())


