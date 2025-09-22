from __future__ import annotations

import os
import time
from typing import List, Dict, Any

import requests

from app.clients.metrics_client import get_latest_metrics, get_alerts, post_alert


WEBHOOK_URL = os.getenv("ALERT_WEBHOOK", "")
STALE_THRESHOLD_SECS = int(os.getenv("STALE_THRESHOLD_SECS", "600"))


def send_webhook(payload: Dict[str, Any]) -> None:
    if not WEBHOOK_URL:
        return
    try:
        requests.post(WEBHOOK_URL, json=payload, timeout=5)
    except Exception:
        pass


def check_and_alert_staleness() -> None:
    now = time.time()
    metrics = get_latest_metrics()
    for m in metrics:
        last_seen = float(m.get("stats", {}).get("last_seen", 0))
        if last_seen and now - last_seen > STALE_THRESHOLD_SECS:
            subject = f"Stale feature: {m['feature']}"
            message = f"Last seen {int(now - last_seen)}s ago"
            post_alert("warning", subject, message, timestamp=now)
            send_webhook({"subject": subject, "message": message, "level": "warning"})


def main() -> None:
    while True:
        check_and_alert_staleness()
        time.sleep(15)


if __name__ == "__main__":
    main()


