from __future__ import annotations

import os
from pydantic import BaseModel, Field


class ServiceEndpoints(BaseModel):
    kafka_bootstrap: str = Field(default_factory=lambda: os.getenv("KAFKA_BOOTSTRAP", "kafka:9092"))
    kafka_topic: str = Field(default_factory=lambda: os.getenv("FEATURE_TOPIC", "features"))
    metrics_api: str = Field(default_factory=lambda: os.getenv("METRICS_API", "http://fastapi-api:8000"))
    metrics_db: str = Field(default_factory=lambda: os.getenv("METRICS_DB", "sqlite:///data/metrics.db"))


class Thresholds(BaseModel):
    psi_threshold: float = float(os.getenv("PSI_THRESHOLD", "0.2"))
    ks_pvalue_threshold: float = float(os.getenv("KS_PVALUE_THRESHOLD", "0.01"))
    staleness_seconds: int = int(os.getenv("STALENESS_SECONDS", str(24*3600)))


class AppConfig(BaseModel):
    endpoints: ServiceEndpoints = Field(default_factory=ServiceEndpoints)
    thresholds: Thresholds = Field(default_factory=Thresholds)


def load_config() -> AppConfig:
    return AppConfig()


