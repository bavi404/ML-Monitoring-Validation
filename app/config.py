from __future__ import annotations

import os
from typing import Any, Dict, Optional

import yaml
from pydantic import BaseModel, Field


class EmailConfig(BaseModel):
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    from_addr: str = "no-reply@example.com"
    to_addr: str | None = None


class AlertsConfig(BaseModel):
    slack_webhook: str | None = None
    email: EmailConfig = Field(default_factory=EmailConfig)


class KafkaConfig(BaseModel):
    bootstrap_servers: str = "kafka:9092"
    topic: str = "feature-events"
    group_id: str = "feature-monitor"


class StreamingConfig(BaseModel):
    kafka: KafkaConfig = Field(default_factory=KafkaConfig)


class ValidationExpectation(BaseModel):
    name: str
    column: str
    type: str
    params: Dict[str, Any] | None = None


class DriftConfig(BaseModel):
    method: str = "ks"
    p_value_threshold: float = 0.01
    psi_threshold: float = 0.2


class ValidationConfig(BaseModel):
    expectations: list[ValidationExpectation] = Field(default_factory=list)
    drift: DriftConfig = Field(default_factory=DriftConfig)


class DashboardConfig(BaseModel):
    refresh_seconds: int = 5


class AppConfig(BaseModel):
    name: str = "feature-monitor"
    metrics_port: int = 9000


class Config(BaseModel):
    app: AppConfig = Field(default_factory=AppConfig)
    streaming: StreamingConfig = Field(default_factory=StreamingConfig)
    alerts: AlertsConfig = Field(default_factory=AlertsConfig)
    validation: ValidationConfig = Field(default_factory=ValidationConfig)
    dashboard: DashboardConfig = Field(default_factory=DashboardConfig)
    staleness_threshold_seconds: int = Field(default=600, alias="staleness.threshold_seconds")


def _env_override(value: Any, env_key: str | None) -> Any:
    if not env_key:
        return value
    env_val = os.getenv(env_key)
    if env_val is None:
        return value
    # attempt to coerce ints/floats where applicable
    if isinstance(value, int):
        try:
            return int(env_val)
        except ValueError:
            return value
    if isinstance(value, float):
        try:
            return float(env_val)
        except ValueError:
            return value
    return env_val


def _expand_env(obj: Any) -> Any:
    # Expand ${ENV:default} patterns in a loaded YAML structure
    if isinstance(obj, dict):
        return {k: _expand_env(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_expand_env(v) for v in obj]
    if isinstance(obj, str):
        # format: ${VAR:default}
        if obj.startswith("${") and obj.endswith("}"):
            body = obj[2:-1]
            if ":" in body:
                key, default = body.split(":", 1)
                return os.getenv(key, default)
            return os.getenv(body, obj)
        return obj
    return obj


def load_config(path: Optional[str] = None) -> Config:
    path = path or os.getenv("APP_CONFIG_PATH", "config/base.yaml")
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    expanded = _expand_env(raw)
    return Config.model_validate(expanded)


