from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TimePoint(BaseModel):
    t: datetime
    value: float


class Thresholds(BaseModel):
    amber: float
    red: float


class EnvironmentSnapshot(BaseModel):
    vessel_id: str
    timestamp: datetime
    wind_ms: float
    wind_gust_ms: float
    wind_dir_from_deg: float
    temperature_c: float
    humidity_pct: float
    hs_m: float
    tp_s: float
    wave_dir_from_deg: float
    cur_ms: float
    cur_dir_from_deg: float
    sea_level_m: float
    alert_level: str


class EnvironmentTimeSeries(BaseModel):
    vessel_id: str
    parameter: str
    unit: str
    freq: str
    series: list[TimePoint]
    thresholds: Optional[Thresholds] = None


class DailyOverlayDay(BaseModel):
    date: str
    hourly: list[float]


class DailyOverlay(BaseModel):
    vessel_id: str
    parameter: str
    unit: str
    overlay_type: str
    days: list[DailyOverlayDay]
