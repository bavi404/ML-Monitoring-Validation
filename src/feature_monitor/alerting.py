from __future__ import annotations

import os
import time
from datetime import datetime
from enum import Enum
from typing import Dict, Any, List, Optional

import requests

from .config import load_config
from .storage import post_metrics


class AlertSeverity(Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class AlertCondition:
    def __init__(self, feature_name: str, metric: str, value: float, threshold: float, 
                 severity: AlertSeverity, sample_values: Optional[List[float]] = None):
        self.feature_name = feature_name
        self.metric = metric
        self.value = value
        self.threshold = threshold
        self.severity = severity
        self.sample_values = sample_values or []
        self.timestamp = datetime.now()


class AlertManager:
    def __init__(self):
        self.cfg = load_config()
        self.webhook_url = os.getenv("ALERT_WEBHOOK_URL", "")
        self.slack_webhook = os.getenv("SLACK_WEBHOOK_URL", "")
    
    def create_alert_payload(self, condition: AlertCondition) -> Dict[str, Any]:
        """Create standardized alert payload."""
        return {
            "feature_name": condition.feature_name,
            "metric": condition.metric,
            "value": condition.value,
            "threshold": condition.threshold,
            "severity": condition.severity.value,
            "timestamp": condition.timestamp.isoformat(),
            "sample_values": condition.sample_values[:5]  # Limit to 5 samples
        }
    
    def send_alert(self, condition: AlertCondition) -> None:
        """Send alert via multiple channels."""
        payload = self.create_alert_payload(condition)
        
        # Write to SQLite alerts table
        self._write_to_database(payload)
        
        # Send to webhook if configured
        if self.webhook_url:
            self._send_webhook(payload, self.webhook_url)
        
        # Send to Slack if configured
        if self.slack_webhook:
            self._send_slack_alert(payload)
    
    def _write_to_database(self, payload: Dict[str, Any]) -> None:
        """Write alert to SQLite database."""
        try:
            from app.metrics_store.db import get_conn, insert_alert
            conn = get_conn()
            insert_alert(
                conn,
                time.time(),
                payload["severity"],
                f"{payload['metric']} alert for {payload['feature_name']}",
                f"Value {payload['value']} exceeds threshold {payload['threshold']}"
            )
        except Exception as e:
            print(f"Failed to write alert to database: {e}")
    
    def _send_webhook(self, payload: Dict[str, Any], webhook_url: str) -> None:
        """Send alert to generic webhook."""
        try:
            requests.post(webhook_url, json=payload, timeout=5)
        except Exception as e:
            print(f"Failed to send webhook alert: {e}")
    
    def _send_slack_alert(self, payload: Dict[str, Any]) -> None:
        """Send alert to Slack webhook."""
        try:
            severity_emoji = {
                "INFO": "ℹ️",
                "WARNING": "⚠️", 
                "CRITICAL": "🚨"
            }
            
            slack_payload = {
                "text": f"{severity_emoji.get(payload['severity'], '📊')} Feature Alert",
                "attachments": [{
                    "color": "good" if payload["severity"] == "INFO" else 
                            "warning" if payload["severity"] == "WARNING" else "danger",
                    "fields": [
                        {"title": "Feature", "value": payload["feature_name"], "short": True},
                        {"title": "Metric", "value": payload["metric"], "short": True},
                        {"title": "Value", "value": str(payload["value"]), "short": True},
                        {"title": "Threshold", "value": str(payload["threshold"]), "short": True},
                        {"title": "Severity", "value": payload["severity"], "short": True},
                        {"title": "Timestamp", "value": payload["timestamp"], "short": False}
                    ]
                }]
            }
            
            requests.post(self.slack_webhook, json=slack_payload, timeout=5)
        except Exception as e:
            print(f"Failed to send Slack alert: {e}")
    
    def check_psi_alert(self, feature_name: str, psi_value: float, sample_values: List[float] = None) -> None:
        """Check PSI threshold and create alert if needed."""
        psi_threshold = self.cfg.thresholds.psi_threshold
        
        if psi_value > 0.4:  # CRITICAL threshold
            condition = AlertCondition(
                feature_name=feature_name,
                metric="PSI",
                value=psi_value,
                threshold=0.4,
                severity=AlertSeverity.CRITICAL,
                sample_values=sample_values
            )
            self.send_alert(condition)
        elif psi_value > psi_threshold:  # WARNING threshold
            condition = AlertCondition(
                feature_name=feature_name,
                metric="PSI",
                value=psi_value,
                threshold=psi_threshold,
                severity=AlertSeverity.WARNING,
                sample_values=sample_values
            )
            self.send_alert(condition)
    
    def check_ks_alert(self, feature_name: str, pvalue: float, sample_values: List[float] = None) -> None:
        """Check KS test p-value and create alert if needed."""
        ks_threshold = self.cfg.thresholds.ks_pvalue_threshold
        
        if pvalue < ks_threshold:
            condition = AlertCondition(
                feature_name=feature_name,
                metric="KS_pvalue",
                value=pvalue,
                threshold=ks_threshold,
                severity=AlertSeverity.WARNING,
                sample_values=sample_values
            )
            self.send_alert(condition)
    
    def check_staleness_alert(self, feature_name: str, last_seen: datetime) -> None:
        """Check feature staleness and create alert if needed."""
        staleness_threshold = self.cfg.thresholds.staleness_seconds
        time_diff = (datetime.now() - last_seen).total_seconds()
        
        if time_diff > 7 * staleness_threshold:  # CRITICAL: 7x threshold
            condition = AlertCondition(
                feature_name=feature_name,
                metric="staleness_seconds",
                value=time_diff,
                threshold=7 * staleness_threshold,
                severity=AlertSeverity.CRITICAL
            )
            self.send_alert(condition)
        elif time_diff > staleness_threshold:  # WARNING: normal threshold
            condition = AlertCondition(
                feature_name=feature_name,
                metric="staleness_seconds",
                value=time_diff,
                threshold=staleness_threshold,
                severity=AlertSeverity.WARNING
            )
            self.send_alert(condition)
    
    def check_schema_violations_alert(self, feature_name: str, violation_rate: float, 
                                    total_rows: int, sample_values: List[float] = None) -> None:
        """Check schema violation rate and create alert if > 1%."""
        if violation_rate > 0.01:  # 1% threshold
            condition = AlertCondition(
                feature_name=feature_name,
                metric="schema_violation_rate",
                value=violation_rate,
                threshold=0.01,
                severity=AlertSeverity.WARNING,
                sample_values=sample_values
            )
            self.send_alert(condition)


def main() -> None:
    """Alert worker main loop."""
    alert_manager = AlertManager()
    
    while True:
        try:
            # This would implement the actual monitoring logic
            # For now, placeholder implementation
            pass
        except Exception as e:
            print(f"Alert worker error: {e}")
        
        time.sleep(60)  # Check every minute


if __name__ == "__main__":
    main()