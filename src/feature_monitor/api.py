from __future__ import annotations

from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Any, Dict, List, Optional

from app.metrics_store.db import get_conn, latest_metrics, timeseries, recent_alerts
from .schema import FeatureRow
from .utils import is_stale


app = FastAPI(title="Feature Monitor API")
conn = get_conn()


class FeatureSummary(BaseModel):
    name: str
    last_seen: datetime
    stale: bool
    metrics: Dict[str, Any]


class ValidationRequest(BaseModel):
    feature_row: Dict[str, Any]


class ValidationResponse(BaseModel):
    valid: bool
    errors: List[str]


@app.get("/features", response_model=List[FeatureSummary])
def get_features():
    """List features with latest metrics, last_seen, and stale flag."""
    data = latest_metrics(conn)
    features = []
    
    for feature_name, ts, stats, drift in data:
        last_seen = datetime.fromtimestamp(ts)
        stale = is_stale(last_seen, 86400)  # 24 hours default threshold
        
        features.append(FeatureSummary(
            name=feature_name,
            last_seen=last_seen,
            stale=stale,
            metrics=stats
        ))
    
    return features


@app.get("/features/{name}/metrics")
def get_feature_metrics(
    name: str,
    from_time: Optional[datetime] = Query(None, alias="from"),
    to_time: Optional[datetime] = Query(None, alias="to"),
    limit: int = Query(200, le=1000)
):
    """Get time-series metrics for a specific feature."""
    data = timeseries(conn, name, limit)
    
    # Filter by time range if provided
    if from_time or to_time:
        filtered_data = []
        for ts, stats, drift in data:
            record_time = datetime.fromtimestamp(ts)
            if from_time and record_time < from_time:
                continue
            if to_time and record_time > to_time:
                continue
            filtered_data.append((ts, stats, drift))
        data = filtered_data
    
    return [
        {
            "timestamp": datetime.fromtimestamp(ts).isoformat(),
            "stats": stats,
            "drift": drift
        }
        for ts, stats, drift in data
    ]


@app.get("/alerts")
def get_alerts(limit: int = Query(100, le=500)):
    """List recent alerts."""
    rows = recent_alerts(conn, limit)
    return [
        {
            "timestamp": datetime.fromtimestamp(ts).isoformat(),
            "level": level,
            "subject": subject,
            "message": message
        }
        for ts, level, subject, message in rows
    ]


@app.post("/validate", response_model=ValidationResponse)
def validate_feature_row(request: ValidationRequest):
    """Validate a single feature row against schema."""
    try:
        # Validate against Pydantic schema
        FeatureRow.model_validate(request.feature_row)
        return ValidationResponse(valid=True, errors=[])
    except Exception as e:
        return ValidationResponse(valid=False, errors=[str(e)])


# Legacy endpoints for backward compatibility
@app.get("/metrics/latest")
def metrics_latest():
    """Legacy endpoint for backward compatibility."""
    data = latest_metrics(conn)
    return [
        {"feature": f, "timestamp": ts, "stats": s, "drift": d}
        for f, ts, s, d in data
    ]


@app.get("/metrics/{feature}")
def metrics_feature(feature: str, limit: int = 200):
    """Legacy endpoint for backward compatibility."""
    data = timeseries(conn, feature, limit)
    return [
        {"timestamp": ts, "stats": s, "drift": d}
        for ts, s, d in data
    ]


