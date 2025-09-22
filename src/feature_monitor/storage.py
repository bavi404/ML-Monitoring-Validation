from __future__ import annotations

import json
import os
import sqlite3
from typing import Any, Dict, List

import requests


METRICS_API = os.getenv("METRICS_API", "http://fastapi-api:8000")
SQLITE_PATH = os.getenv("FALLBACK_SQLITE", "data/metrics_fallback.db")


def post_metrics(batch: List[Dict[str, Any]]) -> None:
    try:
        requests.post(f"{METRICS_API}/metrics", json=batch, timeout=10).raise_for_status()
    except Exception:
        _sqlite_write_metrics(batch)


def _sqlite_conn() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(SQLITE_PATH), exist_ok=True)
    conn = sqlite3.connect(SQLITE_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS metrics (feature TEXT, ts REAL, stats TEXT, drift TEXT)")
    return conn


def _sqlite_write_metrics(batch: List[Dict[str, Any]]) -> None:
    conn = _sqlite_conn()
    with conn:
        for m in batch:
            conn.execute(
                "INSERT INTO metrics(feature, ts, stats, drift) VALUES (?, ?, ?, ?)",
                (m["feature"], m["timestamp"], json.dumps(m.get("stats", {})), json.dumps(m.get("drift", {}))),
            )


