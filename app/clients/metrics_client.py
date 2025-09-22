from __future__ import annotations

import os
from typing import Any, Dict, List

import requests


METRICS_API = os.getenv("METRICS_API", "http://metrics:8000")


def post_metrics(batch: List[Dict[str, Any]]) -> None:
    requests.post(f"{METRICS_API}/metrics", json=batch, timeout=10).raise_for_status()


def post_alert(level: str, subject: str, message: str, timestamp: float | None = None) -> None:
    payload = {"level": level, "subject": subject, "message": message}
    if timestamp is not None:
        payload["timestamp"] = timestamp
    requests.post(f"{METRICS_API}/alerts", json=payload, timeout=10).raise_for_status()


def get_latest_metrics() -> List[Dict[str, Any]]:
    resp = requests.get(f"{METRICS_API}/metrics/latest", timeout=10)
    resp.raise_for_status()
    return resp.json()


def get_alerts(limit: int = 100) -> List[Dict[str, Any]]:
    resp = requests.get(f"{METRICS_API}/alerts", params={"limit": limit}, timeout=10)
    resp.raise_for_status()
    return resp.json()


