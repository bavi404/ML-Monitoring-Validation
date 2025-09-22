from __future__ import annotations

import os
from pydantic import BaseModel, Field


class ServiceEndpoints(BaseModel):
    kafka_bootstrap: str = Field(default_factory=lambda: os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092"))
    kafka_topic: str = Field(default_factory=lambda: os.getenv("KAFKA_TOPIC", "feature-events"))
    metrics_api: str = Field(default_factory=lambda: os.getenv("METRICS_API", "http://fastapi-api:8000"))


class Thresholds(BaseModel):
    ks_pvalue: float = float(os.getenv("KS_PVALUE", "0.01"))
    psi_threshold: float = float(os.getenv("PSI_THRESHOLD", "0.2"))
    stale_seconds: int = int(os.getenv("STALE_THRESHOLD_SECS", "600"))


class AppConfig(BaseModel):
    endpoints: ServiceEndpoints = Field(default_factory=ServiceEndpoints)
    thresholds: Thresholds = Field(default_factory=Thresholds)


def load_config() -> AppConfig:
    return AppConfig()


