from __future__ import annotations

import os
import time
from typing import Dict, Any

import requests

from .config import load_config
from .storage import post_metrics


def send_webhook(payload: Dict[str, Any], webhook_url: str) -> None:
    """Send alert to webhook URL."""
    try:
        requests.post(webhook_url, json=payload, timeout=5)
    except Exception:
        pass


def check_staleness_and_alert() -> None:
    """Check for stale features and send alerts."""
    cfg = load_config()
    # This would query the metrics store for last_seen timestamps
    # and compare against STALENESS_THRESHOLD_SECONDS
    # For now, placeholder implementation
    pass


def main() -> None:
    """Alert worker main loop."""
    while True:
        check_staleness_and_alert()
        time.sleep(60)  # Check every minute


if __name__ == "__main__":
    main()
