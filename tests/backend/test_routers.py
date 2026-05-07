"""
Basic smoke tests for all domain routers.
Run: pytest tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)
VESSEL = "SHIP_A_RTM"
JETTY  = "JTY_ROT_01"


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_environment_snapshot():
    r = client.get("/api/v1/environment", params={"vessel_id": VESSEL})
    assert r.status_code == 200
    data = r.json()
    assert "wind_ms" in data
    assert data["alert_level"] in ("OK", "AMBER", "RED")


def test_environment_wind_speed():
    r = client.get("/api/v1/environment/wind-speed", params={"vessel_id": VESSEL})
    assert r.status_code == 200
    assert "series" in r.json()


def test_environment_overlay():
    r = client.get("/api/v1/environment/overlays/daily",
                   params={"vessel_id": VESSEL, "parameter": "wind_ms"})
    assert r.status_code == 200
    assert "days" in r.json()


def test_motion_snapshot():
    r = client.get("/api/v1/motion", params={"vessel_id": VESSEL})
    assert r.status_code == 200
    data = r.json()
    assert "roll_deg" in data


def test_motion_roll():
    r = client.get("/api/v1/motion/roll-deg", params={"vessel_id": VESSEL})
    assert r.status_code == 200


def test_tension_snapshot():
    r = client.get("/api/v1/tension", params={"vessel_id": VESSEL, "normalize": True})
    assert r.status_code == 200
    data = r.json()
    assert "lines" in data and len(data["lines"]) > 0


def test_tension_line():
    r = client.get("/api/v1/tension/line-1", params={"vessel_id": VESSEL})
    assert r.status_code == 200


def test_heatmap_stress():
    r = client.get("/api/v1/heatmap/stress", params={"vessel_id": VESSEL})
    assert r.status_code == 200
    assert "matrix" in r.json()


def test_docking_status():
    r = client.get("/api/v1/docking/status", params={"vessel_id": VESSEL})
    assert r.status_code == 200
    assert "dock_level" in r.json()


def test_docking_approach():
    r = client.get("/api/v1/docking/approach", params={"vessel_id": VESSEL, "hours": 12})
    assert r.status_code == 200
    assert "timeline" in r.json()


def test_decision_recommendations():
    r = client.get("/api/v1/decision/recommendations", params={"vessel_id": VESSEL})
    assert r.status_code == 200
    assert "recommendations" in r.json()


def test_decision_risk():
    r = client.get("/api/v1/decision/risk-analysis", params={"vessel_id": VESSEL})
    assert r.status_code == 200
    assert "risk_score" in r.json()


def test_jetty_status():
    r = client.get("/api/v1/jetty/status", params={"jetty_id": JETTY})
    assert r.status_code == 200
    assert "berths" in r.json()


def test_jetty_alerts():
    r = client.get("/api/v1/jetty/alerts", params={"jetty_id": JETTY})
    assert r.status_code == 200
