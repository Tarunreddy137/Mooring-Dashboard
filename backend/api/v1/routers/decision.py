"""Decision router"""
from fastapi import APIRouter, Query
from datetime import datetime, timezone
import uuid, random
from backend.services.data_generator import get_environment, get_tensions, get_motion, get_docking
from backend.services.alert_engine import classify, build_kpis
from backend.core.thresholds import (MBL_PER_LINE_N, AMBER_T_FRAC, RED_T_FRAC,
                                      AMBER_WIND_MS, RED_WIND_MS, AMBER_HS_M, RED_HS_M)
from backend.api.v1.models.models import (Recommendations, Recommendation, RiskAnalysis,
                                           RiskBreakdown, ActionLog)
from pydantic import BaseModel
import pandas as pd

router = APIRouter(prefix="/decision", tags=["Decision"])


@router.get("/recommendations", response_model=Recommendations)
def get_recommendations(
    vessel_id: str = Query(...),
    horizon_h: int = Query(6, ge=1, le=72),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    env = get_environment(vessel_id, history_h, forecast_d)
    tens = get_tensions(vessel_id, 12, history_h, forecast_d)
    kpis = build_kpis(env, tens)
    recs = []
    rank = 1
    if kpis["t_status"] in ("AMBER", "RED"):
        recs.append(Recommendation(rank=rank, priority="HIGH", domain="tension",
            action=f"Inspect & ease {kpis['max_t_line']} — at {kpis['max_t_pct']:.1f}%MBL",
            confidence=0.87, supporting_signals=[f"wind_ms={kpis['wind_ms']:.1f}", f"hs_m={kpis['hs_m']:.2f}"]))
        rank += 1
    if kpis["wind_status"] in ("AMBER", "RED"):
        recs.append(Recommendation(rank=rank, priority="MEDIUM", domain="environment",
            action="Issue wind advisory — sustained speeds approaching red threshold",
            confidence=0.79, supporting_signals=[f"wind_ms={kpis['wind_ms']:.1f}", f"gust_ms={kpis['wind_gust_ms']:.1f}"]))
        rank += 1
    if kpis["hs_status"] in ("AMBER", "RED"):
        recs.append(Recommendation(rank=rank, priority="MEDIUM", domain="environment",
            action="Review mooring plan — wave height elevated",
            confidence=0.71, supporting_signals=[f"hs_m={kpis['hs_m']:.2f}"]))
        rank += 1
    if not recs:
        recs.append(Recommendation(rank=1, priority="LOW", domain="all",
            action="All parameters nominal — continue routine monitoring",
            confidence=0.95, supporting_signals=["status=OK"]))
    return Recommendations(vessel_id=vessel_id, generated_at=datetime.now(timezone.utc),
                            horizon_h=horizon_h, recommendations=recs)


@router.get("/risk-analysis", response_model=RiskAnalysis)
def get_risk(
    vessel_id: str = Query(...),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    env = get_environment(vessel_id, history_h, forecast_d)
    tens = get_tensions(vessel_id, 12, history_h, forecast_d)
    motion = get_motion(vessel_id, history_h, forecast_d)
    dock = get_docking(vessel_id, history_h, forecast_d)
    now = pd.Timestamp.now(tz="UTC")

    def _row(df): return df[df.index <= now].iloc[-1] if (df.index <= now).any() else df.iloc[0]
    er = _row(env); tr = _row(tens); dr = _row(dock)
    t_cols = [c for c in tens.columns if c.endswith("_T_N")]
    max_pct = float(tens[t_cols].max().max()) / MBL_PER_LINE_N
    env_risk = min(1.0, max(float(er.wind_ms) / RED_WIND_MS, float(er.hs_m) / RED_HS_M))
    mot_risk = 0.3
    ten_risk = min(1.0, max_pct / RED_T_FRAC)
    dck_risk = min(1.0, float(dr.dock_level) / 2.0)
    composite = round((env_risk * 0.3 + mot_risk * 0.2 + ten_risk * 0.35 + dck_risk * 0.15), 3)
    lbl = "LOW" if composite < 0.35 else ("MEDIUM" if composite < 0.65 else "HIGH")
    return RiskAnalysis(vessel_id=vessel_id, risk_score=composite, risk_label=lbl,
                         breakdown=RiskBreakdown(environment=round(env_risk,3), motion=round(mot_risk,3),
                                                  tension=round(ten_risk,3), docking=round(dck_risk,3)),
                         trend="RISING" if composite > 0.5 else "STABLE")


class ActionBody(BaseModel):
    vessel_id: str
    action_code: str
    operator_id: str
    line_id: str | None = None
    notes: str | None = None

@router.post("/actions", response_model=ActionLog)
def log_action(body: ActionBody):
    return ActionLog(action_id=f"act_{datetime.now(timezone.utc).strftime('%Y%m%d')}_{uuid.uuid4().hex[:4]}",
                     status="logged", timestamp=datetime.now(timezone.utc))
