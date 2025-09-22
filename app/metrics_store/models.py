from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class MetricPoint:
    feature: str
    timestamp: float
    stats: Dict[str, Any]
    drift: Dict[str, Any] | None = None


@dataclass
class AlertItem:
    timestamp: float
    level: str
    subject: str
    message: str


