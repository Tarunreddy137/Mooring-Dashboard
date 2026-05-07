from fastapi import APIRouter, Query
from datetime import datetime, timezone
import pandas as pd
from backend.services.data_generator import get_environment, SHIPS
from backend.services.alert_engine import classify, label
from backend.core.thresholds import AMBER_WIND_MS, RED_WIND_MS, AMBER_HS_M, RED_HS_M, AMBER_CUR_MS, RED_CUR_MS
from backend.api.v1.models.environment import (
    EnvironmentSnapshot, EnvironmentTimeSeries, TimePoint, Thresholds, DailyOverlay, DailyOverlayDay
)

router = APIRouter(prefix="/environment", tags=["Environment"])

PARAM_META = {
    "wind_ms":     ("wind_speed",   "m/s",  AMBER_WIND_MS, RED_WIND_MS),
    "wind_gust_ms":("wind_gust",    "m/s",  AMBER_WIND_MS * 1.2, RED_WIND_MS * 1.2),
    "hs_m":        ("wave_height",  "m",    AMBER_HS_M, RED_HS_M),
    "tp_s":        ("wave_period",  "s",    None, None),
    "cur_ms":      ("current_speed","m/s",  AMBER_CUR_MS, RED_CUR_MS),
    "sea_level_m": ("sea_level",    "m",    None, None),
    "temperature_c":("temperature", "°C",   None, None),
    "humidity_pct": ("humidity",    "%",    None, None),
}


@router.get("", response_model=EnvironmentSnapshot, summary="Current environment snapshot")
def get_env_snapshot(
    vessel_id: str = Query(..., description="Vessel identifier"),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    env = get_environment(vessel_id, history_h, forecast_d)
    now = pd.Timestamp.now(tz="UTC")
    row = env[env.index <= now].iloc[-1] if (env.index <= now).any() else env.iloc[0]
    level = max(
        classify(float(row.wind_ms), AMBER_WIND_MS, RED_WIND_MS),
        classify(float(row.hs_m),    AMBER_HS_M,    RED_HS_M),
        classify(float(row.cur_ms),  AMBER_CUR_MS,  RED_CUR_MS),
    )
    return EnvironmentSnapshot(
        vessel_id=vessel_id, timestamp=row.name.to_pydatetime(),
        wind_ms=float(row.wind_ms), wind_gust_ms=float(row.wind_gust_ms),
        wind_dir_from_deg=float(row.wind_dir_from_deg),
        temperature_c=float(row.temperature_c), humidity_pct=float(row.humidity_pct),
        hs_m=float(row.hs_m), tp_s=float(row.tp_s),
        wave_dir_from_deg=float(row.wave_dir_from_deg),
        cur_ms=float(row.cur_ms), cur_dir_from_deg=float(row.cur_dir_from_deg),
        sea_level_m=float(row.sea_level_m), alert_level=label(level),
    )


def _ts_route(col: str):
    """Factory that builds a GET time-series endpoint for a single env column."""
    param_name, unit, amber, red = PARAM_META[col]

    @router.get(f"/{param_name.replace('_','-')}", response_model=EnvironmentTimeSeries,
                summary=f"{param_name.replace('_',' ').title()} time-series")
    def _handler(
        vessel_id: str = Query(...),
        freq: str = Query("1h", pattern="^(1h|3h|6h)$"),
        history_h: int = Query(24),
        forecast_d: int = Query(7),
    ):
        env = get_environment(vessel_id, history_h, forecast_d)
        series = env[col].resample(freq).mean().dropna()
        thr = Thresholds(amber=amber, red=red) if amber is not None else None
        return EnvironmentTimeSeries(
            vessel_id=vessel_id, parameter=param_name, unit=unit, freq=freq,
            series=[TimePoint(t=t.to_pydatetime(), value=round(float(v), 3)) for t, v in series.items()],
            thresholds=thr,
        )
    return _handler

# Register time-series routes for all parameters
for _col in PARAM_META:
    _ts_route(_col)


@router.get("/overlays/daily", response_model=DailyOverlay, summary="Daily 0–24h overlay")
def get_daily_overlay(
    vessel_id: str = Query(...),
    parameter: str = Query("wind_ms"),
    days: int = Query(7, ge=1, le=14),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    env = get_environment(vessel_id, history_h, forecast_d)
    col = parameter
    if col not in env.columns:
        col = next((k for k, v in PARAM_META.items() if v[0] == parameter), parameter)
    meta = PARAM_META.get(col, (col, "unit", None, None))
    s = env[col].dropna()
    date_groups = {}
    for ts, val in s.items():
        d = str(ts.date())
        date_groups.setdefault(d, [None] * 24)
        date_groups[d][ts.hour] = round(float(val), 3)
    overlay_days = [DailyOverlayDay(date=d, hourly=[v or 0.0 for v in h]) for d, h in list(date_groups.items())[:days]]
    return DailyOverlay(vessel_id=vessel_id, parameter=meta[0], unit=meta[1],
                        overlay_type="daily", days=overlay_days)


@router.get("/overlays/hourly", response_model=DailyOverlay, summary="Hourly overlay (same as daily)")
def get_hourly_overlay(
    vessel_id: str = Query(...),
    parameter: str = Query("wind_ms"),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    return get_daily_overlay(vessel_id, parameter, 3, history_h, forecast_d)
