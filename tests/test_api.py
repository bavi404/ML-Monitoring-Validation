import pytest
from fastapi.testclient import TestClient
from src.feature_monitor.api import app


client = TestClient(app)


def test_metrics_latest():
    """Test metrics latest endpoint."""
    response = client.get("/metrics/latest")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_metrics_feature():
    """Test feature metrics endpoint."""
    response = client.get("/metrics/test_feature")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_alerts():
    """Test alerts endpoint."""
    response = client.get("/alerts")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
