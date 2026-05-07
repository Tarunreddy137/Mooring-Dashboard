from fastapi import APIRouter, Query
from datetime import datetime, timezone
import pandas as pd
from backend.services.data_generator import get_jetty_load, JETTYS
from backend.api.v1.models.models import (
    JettyStatus, Berth, JettyAvailability, AvailabilityWindow, JettyAlerts, JettyAlert
)

router = APIRouter(prefix="/jetty", tags=["Jetty"])


@router.get("/status", response_model=JettyStatus)
def jetty_status(jetty_id: str = Query(...)):
    meta = JETTYS.get(jetty_id, JETTYS["JTY_ROT_01"])
    df = get_jetty_load(jetty_id)
    now = pd.Timestamp.now(tz="UTC")
    row = df[df.index <= now].iloc[-1] if (df.index <= now).any() else df.iloc[0]
    occ = int(row.occupied_berths)
    berths = [Berth(id=f"berth_{i+1:02d}",
                    status="OCCUPIED" if i < occ else "AVAILABLE",
                    vessel_id=f"VESSEL_{i+1:02d}" if i < occ else None)
              for i in range(meta["max_vessels"])]
    alert = "AMBER" if float(row.fender_load_pct) >= 70 else "OK"
    return JettyStatus(jetty_id=jetty_id, timestamp=row.name.to_pydatetime(),
                        operational=True, berths=berths, structural_alert=alert)


@router.get("/load")
def jetty_load(
    jetty_id: str = Query(...),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    df = get_jetty_load(jetty_id, history_h, forecast_d)
    return {"jetty_id": jetty_id,
            "series": [{"t": t.isoformat(), "fender_load_pct": round(float(r.fender_load_pct), 1),
                         "berth_load_t": round(float(r.berth_load_t), 1)}
                        for t, r in df.iterrows()]}


@router.get("/availability", response_model=JettyAvailability)
def jetty_availability(
    jetty_id: str = Query(...),
    min_depth_m: float = Query(0.0),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    df = get_jetty_load(jetty_id, history_h, forecast_d)
    now = pd.Timestamp.now(tz="UTC")
    future = df[df.index >= now]
    meta = JETTYS.get(jetty_id, JETTYS["JTY_ROT_01"])
    windows = []
    for t, r in future.head(24).iterrows():
        occ = int(r.occupied_berths)
        for i in range(meta["max_vessels"]):
            if i >= occ:
                windows.append(AvailabilityWindow(
                    berth_id=f"berth_{i+1:02d}",
                    from_=t.to_pydatetime(),
                    to=(t + pd.Timedelta(hours=1)).to_pydatetime(),
                    dock_level=0,
                    ukc_m=round(2.0 + float(r.fender_load_pct) / 100, 2),
                ))
    return JettyAvailability(jetty_id=jetty_id, windows=windows[:10])


@router.get("/alerts", response_model=JettyAlerts)
def jetty_alerts(
    jetty_id: str = Query(...),
    level: str = Query(None, pattern="^(AMBER|RED)$"),
):
    df = get_jetty_load(jetty_id)
    now = pd.Timestamp.now(tz="UTC")
    row = df[df.index <= now].iloc[-1] if (df.index <= now).any() else df.iloc[0]
    alerts = []
    if float(row.fender_load_pct) >= 70:
        lbl = "RED" if float(row.fender_load_pct) >= 90 else "AMBER"
        if not level or level == lbl:
            alerts.append(JettyAlert(
                id="alrt_jty_001", level=lbl, type="load",
                message=f"Fender load at {row.fender_load_pct:.0f}% capacity",
                since=row.name.to_pydatetime(),
            ))
    return JettyAlerts(jetty_id=jetty_id, alerts=alerts)
