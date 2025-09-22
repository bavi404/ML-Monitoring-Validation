from __future__ import annotations

from pydantic import BaseModel, Field


class FeatureRow(BaseModel):
    feature_name: str = Field(...)
    feature_value: float
    category: str
    timestamp: int


class FeatureMeta(BaseModel):
    name: str
    description: str | None = None
    owner: str | None = None


