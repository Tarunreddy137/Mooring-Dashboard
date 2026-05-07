"""
Synthetic data generator.
Produces deterministic, realistic-looking time-series for all domains.
Replace the public methods with real database / sensor queries.
"""
from __future__ import annotations
import math
import numpy as np
import pandas as pd
from functools import lru_cache
from backend.core.thresholds import MBL_PER_LINE_N


SHIPS: dict[str, dict] = {
    "SHIP_A_RTM": dict(lat=51.95, lon=4.05,   berth_heading_deg=90.0,  water_depth_m=15.0),
    "SHIP_B_SGP": dict(lat=1.264, lon=103.84, berth_heading_deg=270.0, water_depth_m=18.0),
}

JETTYS: dict[str, dict] = {
    "JTY_ROT_01": dict(lat=51.94, lon=4.04, max_vessels=4),
    "JTY_SGP_01": dict(lat=1.260, lon=103.83, max_vessels=3),
}


def _rng(seed_str: str) -> np.random.Generator:
    return np.random.default_rng(abs(hash(seed_str)) % 99_999)


def _time_index(vessel_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DatetimeIndex:
    now = pd.Timestamp.now(tz="UTC").floor("h")
    return pd.date_range(
        now - pd.Timedelta(hours=history_h),
        now + pd.Timedelta(days=forecast_d),
        freq="h",
    )


# ── Environment ───────────────────────────────────────────────────────────────

def get_environment(vessel_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    rng = _rng(vessel_id + "env")
    idx = _time_index(vessel_id, history_h, forecast_d)
    n = len(idx); h = np.arange(n)
    wind_ms = np.clip(
        10 + 6 * np.sin(2 * np.pi * h / 24) + np.cumsum(rng.normal(0, 0.3, n)), 0, 35
    )
    return pd.DataFrame(
        {
            "wind_ms":           wind_ms,
            "wind_dir_from_deg": (180 + 40 * np.sin(2 * np.pi * h / 48) + rng.normal(0, 5, n)) % 360,
            "wind_gust_ms":      wind_ms * rng.uniform(1.1, 1.5, n),
            "temperature_c":     15 + 5 * np.sin(2 * np.pi * h / 24) + rng.normal(0, 0.5, n),
            "humidity_pct":      60 + 20 * np.sin(2 * np.pi * h / 48) + rng.normal(0, 2, n),
            "hs_m":    np.clip(0.5 + 0.8 * np.sin(2 * np.pi * h / 36 + 1) + rng.normal(0, 0.2, n), 0, 8),
            "tp_s":    np.clip(6   + 3   * np.sin(2 * np.pi * h / 48)      + rng.normal(0, 0.5, n), 3, 20),
            "wave_dir_from_deg": (220 + 20 * np.sin(2 * np.pi * h / 72)) % 360,
            "cur_ms":  np.clip(0.3 + 0.5 * np.abs(np.sin(2 * np.pi * h / 12.4)) + rng.normal(0, 0.05, n), 0, 3),
            "cur_dir_from_deg":  (90 + 180 * np.sign(np.sin(2 * np.pi * h / 12.4))) % 360,
            "sea_level_m": 1.5 * np.sin(2 * np.pi * h / 12.42) + 0.3 * np.sin(2 * np.pi * h / 24.84),
        },
        index=idx,
    )


# ── 6DOF Motion ───────────────────────────────────────────────────────────────

def get_motion(vessel_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    rng = _rng(vessel_id + "motion")
    idx = _time_index(vessel_id, history_h, forecast_d)
    n = len(idx); h = np.arange(n)
    return pd.DataFrame(
        {
            "surge_m":  np.clip(0.2 + 0.5 * np.sin(2 * np.pi * h / 24)          + rng.normal(0, 0.05, n), 0, 3),
            "sway_m":   np.clip(0.1 + 0.3 * np.abs(np.sin(2 * np.pi * h / 12))  + rng.normal(0, 0.03, n), 0, 2),
            "heave_m":  np.clip(0.05+ 0.4 * np.sin(2 * np.pi * h / 36)          + rng.normal(0, 0.02, n), 0, 2),
            "roll_deg": np.clip(0.5 + 2.5 * np.abs(np.sin(2 * np.pi * h / 18))  + rng.normal(0, 0.2,  n), 0, 12),
            "pitch_deg":np.clip(0.2 + 1.5 * np.sin(2 * np.pi * h / 24 + 0.5)   + rng.normal(0, 0.1,  n), 0, 8),
            "yaw_deg":  np.clip(0.1 + 0.8 * np.abs(np.sin(2 * np.pi * h / 48)) + rng.normal(0, 0.08, n), 0, 5),
        },
        index=idx,
    )


# ── Tensions ──────────────────────────────────────────────────────────────────

def get_tensions(vessel_id: str, n_lines: int = 12,
                 history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    rng = _rng(vessel_id + "tension")
    idx = _time_index(vessel_id, history_h, forecast_d)
    n = len(idx); h = np.arange(n); data: dict = {}
    for i in range(1, n_lines + 1):
        ph  = rng.uniform(0, 2 * math.pi)
        pr  = rng.uniform(18, 30)
        base = rng.uniform(0.15, 0.35) * MBL_PER_LINE_N
        amp  = rng.uniform(0.08, 0.25) * MBL_PER_LINE_N
        data[f"line_{i:02d}_T_N"] = np.clip(
            base + amp * np.abs(np.sin(2 * np.pi * h / pr + ph)) + rng.normal(0, 0.02 * MBL_PER_LINE_N, n),
            0.05 * MBL_PER_LINE_N, 0.85 * MBL_PER_LINE_N,
        )
    return pd.DataFrame(data, index=idx)


# ── Docking ───────────────────────────────────────────────────────────────────

def get_docking(vessel_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    ship  = SHIPS.get(vessel_id, SHIPS["SHIP_A_RTM"])
    env   = get_environment(vessel_id, history_h, forecast_d)
    br    = math.radians(ship["berth_heading_deg"])
    cross_w = np.abs(env["wind_ms"].values * np.sin(np.radians(env["wind_dir_from_deg"].values) - br))
    cross_c = np.abs(env["cur_ms"].values  * np.sin(np.radians(env["cur_dir_from_deg"].values)  - br))
    ukc     = ship["water_depth_m"] + env["sea_level_m"].values - 14.0

    from backend.services.alert_engine import classify
    from backend.core.thresholds import (
        AMBER_CROSSWIND_MS, RED_CROSSWIND_MS,
        AMBER_CROSSCUR_MS,  RED_CROSSCUR_MS,
        AMBER_UKC_M,        RED_UKC_M,
    )

    df = pd.DataFrame(
        {"crosswind_ms": cross_w, "crosscur_ms": cross_c, "ukc_m": ukc},
        index=env.index,
    )
    df["dock_level"] = df.apply(
        lambda r: max(
            classify(r.crosswind_ms, AMBER_CROSSWIND_MS, RED_CROSSWIND_MS),
            classify(r.crosscur_ms,  AMBER_CROSSCUR_MS,  RED_CROSSCUR_MS),
            classify(r.ukc_m,        AMBER_UKC_M,        RED_UKC_M, inv=True),
        ),
        axis=1,
    )
    return df


# ── Jetty ─────────────────────────────────────────────────────────────────────

def get_jetty_load(jetty_id: str, history_h: int = 24, forecast_d: int = 7) -> pd.DataFrame:
    rng = _rng(jetty_id + "load")
    idx_v = _time_index(jetty_id, history_h, forecast_d)
    n = len(idx_v); h = np.arange(n)
    return pd.DataFrame(
        {
            "fender_load_pct": np.clip(40 + 20 * np.sin(2 * np.pi * h / 12) + rng.normal(0, 5, n), 0, 100),
            "berth_load_t":    np.clip(200 + 80 * np.sin(2 * np.pi * h / 24) + rng.normal(0, 10, n), 0, 500),
            "occupied_berths": np.clip(np.round(1.5 + 1.2 * np.sin(2 * np.pi * h / 24) + rng.normal(0, 0.3, n)).astype(int), 0, 4),
        },
        index=idx_v,
    )
