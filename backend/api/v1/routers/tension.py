from fastapi import APIRouter, Query, Path, HTTPException
from datetime import datetime, timezone
import uuid
import pandas as pd
from backend.services.data_generator import get_tensions
from backend.services.alert_engine import classify, label
from backend.core.thresholds import MBL_PER_LINE_N, AMBER_T_FRAC, RED_T_FRAC
from backend.api.v1.models.models import (
    TensionSnapshot, TensionTimeSeries, TensionSummary, LineSnapshot,
    AlertSubscription, TimePoint, Thresholds
)
from pydantic import BaseModel

router = APIRouter(prefix="/tension", tags=["Tensions"])

AMBER_T_N = AMBER_T_FRAC * MBL_PER_LINE_N
RED_T_N   = RED_T_FRAC   * MBL_PER_LINE_N


@router.get("", response_model=TensionSnapshot, summary="All lines — current snapshot")
def get_tension_snapshot(
    vessel_id: str = Query(...),
    n_lines: int = Query(12, ge=1, le=30),
    normalize: bool = Query(False),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    df = get_tensions(vessel_id, n_lines, history_h, forecast_d)
    now = pd.Timestamp.now(tz="UTC")
    row = df[df.index <= now].iloc[-1] if (df.index <= now).any() else df.iloc[0]
    cols = [c for c in df.columns if c.endswith("_T_N")]
    amber_c = sum(1 for c in cols if AMBER_T_N <= float(row[c]) < RED_T_N)
    red_c   = sum(1 for c in cols if float(row[c]) >= RED_T_N)
    lines = [
        LineSnapshot(
            id=c.replace("_T_N", ""),
            tension_N=round(float(row[c]), 0),
            pct_mbl=round(float(row[c]) / MBL_PER_LINE_N * 100, 2),
            alert=label(classify(float(row[c]), AMBER_T_N, RED_T_N)),
        )
        for c in cols
    ]
    return TensionSnapshot(
        vessel_id=vessel_id, timestamp=row.name.to_pydatetime(),
        mbl_N=MBL_PER_LINE_N, lines=lines,
        summary=TensionSummary(max_pct_mbl=max(l.pct_mbl for l in lines),
                                critical_count=red_c, amber_count=amber_c),
    )


@router.get("/line-{n}", response_model=TensionTimeSeries, summary="Single line time-series")
def get_line_series(
    n: int = Path(..., ge=1, le=30),
    vessel_id: str = Query(...),
    normalize: bool = Query(False),
    freq: str = Query("1h"),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    df = get_tensions(vessel_id, max(n, 1), history_h, forecast_d)
    col = f"line_{n:02d}_T_N"
    if col not in df.columns:
        raise HTTPException(404, f"Line {n} not found for vessel {vessel_id}")
    s = df[col].resample(freq).mean().dropna()
    divisor = MBL_PER_LINE_N if normalize else 1.0
    unit = "pct_mbl" if normalize else "N"
    amber = AMBER_T_FRAC * 100 if normalize else AMBER_T_N
    red   = RED_T_FRAC   * 100 if normalize else RED_T_N
    return TensionTimeSeries(
        vessel_id=vessel_id, line_id=col.replace("_T_N", ""),
        unit=unit, mbl_N=MBL_PER_LINE_N,
        series=[TimePoint(t=t.to_pydatetime(), value=round(float(v) / divisor, 4)) for t, v in s.items()],
        thresholds=Thresholds(amber=amber, red=red),
    )


class AlertSubscribeBody(BaseModel):
    vessel_id: str
    webhook_url: str
    amber_pct: float = AMBER_T_FRAC * 100
    red_pct: float   = RED_T_FRAC   * 100


@router.post("/alerts", response_model=AlertSubscription, summary="Subscribe to threshold alerts")
def subscribe_alerts(body: AlertSubscribeBody):
    return AlertSubscription(
        subscription_id=f"sub_t_{uuid.uuid4().hex[:6]}",
        vessel_id=body.vessel_id,
        status="active",
        thresholds=Thresholds(amber=body.amber_pct, red=body.red_pct),
        created_at=datetime.now(timezone.utc),
    )
