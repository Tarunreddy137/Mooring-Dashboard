from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ── Shared ────────────────────────────────────────────────────────────────────
class TimePoint(BaseModel):
    t: datetime
    value: float

class Thresholds(BaseModel):
    amber: float
    red: float


# ── Motion ────────────────────────────────────────────────────────────────────
class MotionSnapshot(BaseModel):
    vessel_id: str
    timestamp: datetime
    surge_m: float
    sway_m: float
    heave_m: float
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    alert_level: str

class MotionTimeSeries(BaseModel):
    vessel_id: str
    dof: str
    unit: str
    series: list[TimePoint]
    thresholds: Optional[Thresholds] = None


# ── Tension ───────────────────────────────────────────────────────────────────
class LineSnapshot(BaseModel):
    id: str
    tension_N: float
    pct_mbl: float
    alert: str

class TensionSummary(BaseModel):
    max_pct_mbl: float
    critical_count: int
    amber_count: int

class TensionSnapshot(BaseModel):
    vessel_id: str
    timestamp: datetime
    mbl_N: float
    lines: list[LineSnapshot]
    summary: TensionSummary

class TensionTimeSeries(BaseModel):
    vessel_id: str
    line_id: str
    unit: str
    mbl_N: float
    series: list[TimePoint]
    thresholds: Optional[Thresholds] = None

class AlertSubscription(BaseModel):
    subscription_id: str
    vessel_id: str
    status: str
    thresholds: Thresholds
    created_at: datetime


# ── Heatmap ───────────────────────────────────────────────────────────────────
class HeatmapResponse(BaseModel):
    vessel_id: str
    type: str
    agg: str
    unit: str
    days: list[str]
    lines: list[str]
    matrix: list[list[float]]


# ── Docking ───────────────────────────────────────────────────────────────────
class DockingStatus(BaseModel):
    vessel_id: str
    timestamp: datetime
    dock_level: int
    dock_label: str
    crosswind_ms: float
    crosscur_ms: float
    ukc_m: float
    next_ok_window: Optional[datetime] = None

class DockingTimelinePoint(BaseModel):
    t: datetime
    level: int
    label: str

class OkWindow(BaseModel):
    from_: datetime
    to: datetime
    duration_h: float

class DockingApproach(BaseModel):
    vessel_id: str
    forecast_hours: int
    timeline: list[DockingTimelinePoint]
    ok_windows: list[OkWindow]

class DockingAlert(BaseModel):
    id: str
    level: str
    trigger: str
    value: float
    threshold: float
    since: datetime

class DockingAlerts(BaseModel):
    vessel_id: str
    alerts: list[DockingAlert]


# ── Decision ──────────────────────────────────────────────────────────────────
class Recommendation(BaseModel):
    rank: int
    priority: str
    domain: str
    action: str
    confidence: float
    supporting_signals: list[str]

class Recommendations(BaseModel):
    vessel_id: str
    generated_at: datetime
    horizon_h: int
    recommendations: list[Recommendation]

class RiskBreakdown(BaseModel):
    environment: float
    motion: float
    tension: float
    docking: float

class RiskAnalysis(BaseModel):
    vessel_id: str
    risk_score: float
    risk_label: str
    breakdown: RiskBreakdown
    trend: str

class ActionLog(BaseModel):
    action_id: str
    status: str
    timestamp: datetime


# ── Jetty ─────────────────────────────────────────────────────────────────────
class Berth(BaseModel):
    id: str
    status: str
    vessel_id: Optional[str] = None

class JettyStatus(BaseModel):
    jetty_id: str
    timestamp: datetime
    operational: bool
    berths: list[Berth]
    structural_alert: str

class AvailabilityWindow(BaseModel):
    berth_id: str
    from_: datetime
    to: datetime
    dock_level: int
    ukc_m: float

class JettyAvailability(BaseModel):
    jetty_id: str
    windows: list[AvailabilityWindow]

class JettyAlert(BaseModel):
    id: str
    level: str
    type: str
    message: str
    since: datetime

class JettyAlerts(BaseModel):
    jetty_id: str
    alerts: list[JettyAlert]
