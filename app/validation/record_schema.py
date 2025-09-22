from __future__ import annotations

from pydantic import BaseModel, Field


class FeatureRecord(BaseModel):
    feature_name: str = Field(...)
    feature_value: float
    category: str
    timestamp: int


