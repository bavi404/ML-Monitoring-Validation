from __future__ import annotations

import threading
from collections import deque
from dataclasses import dataclass, field
from typing import Deque, Dict, List, Optional


@dataclass
class AlertRecord:
    level: str
    subject: str
    message: str
    timestamp: float


@dataclass
class FeatureStat:
    feature: str
    count: int = 0
    mean: float | None = None
    std: float | None = None
    p50: float | None = None
    p95: float | None = None
    last_updated: float | None = None


class InMemoryStore:
    def __init__(self, max_alerts: int = 200):
        self._lock = threading.RLock()
        self.feature_stats: Dict[str, FeatureStat] = {}
        self.alerts: Deque[AlertRecord] = deque(maxlen=max_alerts)
        self.alerts_file_path: str | None = os.getenv("ALERTS_FILE", "data/alerts.jsonl")

    def upsert_feature_stat(self, stat: FeatureStat) -> None:
        with self._lock:
            self.feature_stats[stat.feature] = stat

    def get_feature_stats(self) -> List[FeatureStat]:
        with self._lock:
            return list(self.feature_stats.values())

    def add_alert(self, alert: AlertRecord) -> None:
        with self._lock:
            self.alerts.append(alert)
            # also append to jsonl for dashboard
            try:
                if self.alerts_file_path:
                    os.makedirs(os.path.dirname(self.alerts_file_path), exist_ok=True)
                    with open(self.alerts_file_path, "a", encoding="utf-8") as f:
                        import json

                        f.write(json.dumps(alert.__dict__) + "\n")
            except Exception:
                # best effort persistence
                pass

    def get_alerts(self, limit: int = 100) -> List[AlertRecord]:
        with self._lock:
            return list(self.alerts)[-limit:]


