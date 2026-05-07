from fastapi import APIRouter, Query
from datetime import datetime, timezone
import pandas as pd
from backend.services.data_generator import get_docking
from backend.services.alert_engine import label
from backend.api.v1.models.models import (
    DockingStatus, DockingApproach, DockingTimelinePoint, OkWindow, DockingAlerts, DockingAlert
)

router = APIRouter(prefix="/docking", tags=["Docking"])

LEVEL_LABEL = {0: "OK", 1: "AMBER", 2: "RED"}


@router.get("/status", response_model=DockingStatus, summary="Current docking feasibility")
def docking_status(
    vessel_id: str = Query(...),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    dock = get_docking(vessel_id, history_h, forecast_d)
    now = pd.Timestamp.now(tz="UTC")
    row = dock[dock.index <= now].iloc[-1] if (dock.index <= now).any() else dock.iloc[0]
    future = dock[dock.index > now]
    ok_future = future[future["dock_level"] == 0]
    next_ok = ok_future.index[0].to_pydatetime() if len(ok_future) else None
    return DockingStatus(
        vessel_id=vessel_id, timestamp=row.name.to_pydatetime(),
        dock_level=int(row.dock_level), dock_label=LEVEL_LABEL[int(row.dock_level)],
        crosswind_ms=round(float(row.crosswind_ms), 3),
        crosscur_ms=round(float(row.crosscur_ms), 3),
        ukc_m=round(float(row.ukc_m), 3),
        next_ok_window=next_ok,
    )


@router.get("/approach", response_model=DockingApproach, summary="Approach forecast timeline")
def docking_approach(
    vessel_id: str = Query(...),
    hours: int = Query(24, ge=1, le=168),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    dock = get_docking(vessel_id, history_h, forecast_d)
    now = pd.Timestamp.now(tz="UTC")
    future = dock[dock.index >= now].iloc[:hours]
    timeline = [
        DockingTimelinePoint(t=t.to_pydatetime(), level=int(r.dock_level), label=LEVEL_LABEL[int(r.dock_level)])
        for t, r in future.iterrows()
    ]
    # Build contiguous OK windows
    ok_windows = []
    in_ok = False; start = None
    for tp in timeline:
        if tp.level == 0 and not in_ok:
            in_ok = True; start = tp.t
        elif tp.level != 0 and in_ok:
            ok_windows.append(OkWindow(from_=start, to=tp.t, duration_h=(tp.t - start).total_seconds() / 3600))
            in_ok = False
    if in_ok and start and timeline:
        ok_windows.append(OkWindow(from_=start, to=timeline[-1].t,
                                    duration_h=(timeline[-1].t - start).total_seconds() / 3600))
    return DockingApproach(vessel_id=vessel_id, forecast_hours=hours, timeline=timeline, ok_windows=ok_windows)


@router.get("/position", summary="Vessel position (stub)")
def docking_position(vessel_id: str = Query(...)):
    return {"vessel_id": vessel_id, "lat": 51.95, "lon": 4.05, "heading_deg": 90.0, "status": "MOORED"}


@router.get("/alerts", response_model=DockingAlerts, summary="Active docking alerts")
def docking_alerts(
    vessel_id: str = Query(...),
    level: str = Query(None, pattern="^(AMBER|RED)$"),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    dock = get_docking(vessel_id, history_h, forecast_d)
    now = pd.Timestamp.now(tz="UTC")
    row = dock[dock.index <= now].iloc[-1] if (dock.index <= now).any() else dock.iloc[0]
    alerts = []
    checks = [
        ("crosswind", float(row.crosswind_ms), 5.0, 8.0),
        ("crosscurrent", float(row.crosscur_ms), 0.4, 0.7),
        ("ukc", float(row.ukc_m), 1.5, 0.8),
    ]
    for trigger, val, amber, red in checks:
        inv = trigger == "ukc"
        lvl = 2 if (val <= red if inv else val >= red) else (1 if (val <= amber if inv else val >= amber) else 0)
        if lvl > 0:
            lbl = "AMBER" if lvl == 1 else "RED"
            if level and level != lbl:
                continue
            alerts.append(DockingAlert(
                id=f"alrt_dk_{trigger[:3]}",
                level=lbl, trigger=trigger, value=round(val, 3),
                threshold=red if lvl == 2 else amber,
                since=row.name.to_pydatetime(),
            ))
    return DockingAlerts(vessel_id=vessel_id, alerts=alerts)
