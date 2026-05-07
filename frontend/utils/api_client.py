"""
Thin HTTP client wrapping all backend API calls.
Falls back to direct data_generator calls if the backend is not running.
"""
from __future__ import annotations
import httpx
import pandas as pd
import numpy as np
import streamlit as st

API_BASE = "http://localhost:8000/api/v1"
TIMEOUT  = 8.0


def _get(path: str, params: dict | None = None) -> dict | None:
    try:
        r = httpx.get(f"{API_BASE}{path}", params=params, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def _post(path: str, json: dict) -> dict | None:
    try:
        r = httpx.post(f"{API_BASE}{path}", json=json, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


# ── Helpers ───────────────────────────────────────────────────────────────────

def series_to_df(data: dict | None, t_col="t", v_col="value") -> pd.DataFrame:
    """Convert a {series: [{t, value}]} API response to a DataFrame."""
    if not data or "series" not in data:
        return pd.DataFrame()
    rows = [{"t": pd.Timestamp(p[t_col], tz="UTC"), "value": p[v_col]} for p in data["series"]]
    df = pd.DataFrame(rows).set_index("t")
    return df


# ── Environment ───────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def fetch_env_snapshot(vessel_id: str) -> dict:
    data = _get("/environment", {"vessel_id": vessel_id})
    if data:
        return data
    # fallback
    from backend.services.data_generator import get_environment
    env = get_environment(vessel_id)
    now = pd.Timestamp.now(tz="UTC")
    row = env[env.index <= now].iloc[-1]
    return {k: float(v) if isinstance(v, (np.floating, float)) else v
            for k, v in row.items()} | {"vessel_id": vessel_id, "alert_level": "OK"}


@st.cache_data(ttl=300)
def fetch_env_full(vessel_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    """Return full environment DataFrame (direct generator — fast path for charts)."""
    from backend.services.data_generator import get_environment
    return get_environment(vessel_id, history_h, forecast_d)


@st.cache_data(ttl=300)
def fetch_daily_overlay(vessel_id: str, parameter: str, days: int = 7) -> dict | None:
    return _get("/environment/overlays/daily", {"vessel_id": vessel_id, "parameter": parameter, "days": days})


# ── Motion ────────────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def fetch_motion_snapshot(vessel_id: str) -> dict | None:
    return _get("/motion", {"vessel_id": vessel_id})


@st.cache_data(ttl=300)
def fetch_motion_full(vessel_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    from backend.services.data_generator import get_motion
    return get_motion(vessel_id, history_h, forecast_d)


# ── Tensions ──────────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def fetch_tension_snapshot(vessel_id: str, n_lines: int = 12) -> dict | None:
    return _get("/tension", {"vessel_id": vessel_id, "n_lines": n_lines, "normalize": True})


@st.cache_data(ttl=300)
def fetch_tensions_full(vessel_id: str, n_lines: int = 12,
                        history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    from backend.services.data_generator import get_tensions
    return get_tensions(vessel_id, n_lines, history_h, forecast_d)


# ── Docking ───────────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def fetch_docking_status(vessel_id: str) -> dict | None:
    return _get("/docking/status", {"vessel_id": vessel_id})


@st.cache_data(ttl=300)
def fetch_docking_full(vessel_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    from backend.services.data_generator import get_docking
    return get_docking(vessel_id, history_h, forecast_d)


@st.cache_data(ttl=300)
def fetch_docking_approach(vessel_id: str, hours: int = 24) -> dict | None:
    return _get("/docking/approach", {"vessel_id": vessel_id, "hours": hours})


# ── Decision ──────────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def fetch_recommendations(vessel_id: str, horizon_h: int = 6) -> dict | None:
    return _get("/decision/recommendations", {"vessel_id": vessel_id, "horizon_h": horizon_h})


@st.cache_data(ttl=300)
def fetch_risk(vessel_id: str) -> dict | None:
    return _get("/decision/risk-analysis", {"vessel_id": vessel_id})


def post_action(vessel_id: str, action_code: str, operator_id: str,
                line_id: str | None = None, notes: str | None = None) -> dict | None:
    return _post("/decision/actions", {
        "vessel_id": vessel_id, "action_code": action_code,
        "operator_id": operator_id, "line_id": line_id, "notes": notes,
    })


# ── Jetty ─────────────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)
def fetch_jetty_status(jetty_id: str) -> dict | None:
    return _get("/jetty/status", {"jetty_id": jetty_id})


@st.cache_data(ttl=300)
def fetch_jetty_load_full(jetty_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    from backend.services.data_generator import get_jetty_load
    return get_jetty_load(jetty_id, history_h, forecast_d)


@st.cache_data(ttl=300)
def fetch_jetty_alerts(jetty_id: str) -> dict | None:
    return _get("/jetty/alerts", {"jetty_id": jetty_id})
