from fastapi import APIRouter, Query
import pandas as pd
from backend.services.data_generator import get_motion
from backend.services.alert_engine import classify, label
from backend.core.thresholds import DOF_THRESHOLDS
from backend.api.v1.models.models import MotionSnapshot, MotionTimeSeries, TimePoint, Thresholds

router = APIRouter(prefix="/motion", tags=["6DOF Motion"])

DOF_UNITS = {
    "surge_m": "m", "sway_m": "m", "heave_m": "m",
    "roll_deg": "deg", "pitch_deg": "deg", "yaw_deg": "deg",
}


@router.get("", response_model=MotionSnapshot, summary="Full 6DOF snapshot")
def get_motion_snapshot(
    vessel_id: str = Query(...),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    motion = get_motion(vessel_id, history_h, forecast_d)
    now = pd.Timestamp.now(tz="UTC")
    row = motion[motion.index <= now].iloc[-1] if (motion.index <= now).any() else motion.iloc[0]
    levels = [classify(float(row[col]), DOF_THRESHOLDS[col]["amber"], DOF_THRESHOLDS[col]["red"])
              for col in DOF_UNITS]
    return MotionSnapshot(
        vessel_id=vessel_id, timestamp=row.name.to_pydatetime(),
        surge_m=float(row.surge_m), sway_m=float(row.sway_m), heave_m=float(row.heave_m),
        roll_deg=float(row.roll_deg), pitch_deg=float(row.pitch_deg), yaw_deg=float(row.yaw_deg),
        alert_level=label(max(levels)),
    )


def _dof_route(col: str):
    name = col.replace("_", "-")
    unit = DOF_UNITS[col]

    @router.get(f"/{name}", response_model=MotionTimeSeries, summary=f"{col} time-series")
    def _handler(
        vessel_id: str = Query(...),
        freq: str = Query("1h"),
        history_h: int = Query(24),
        forecast_d: int = Query(7),
    ):
        motion = get_motion(vessel_id, history_h, forecast_d)
        s = motion[col].resample(freq).mean().dropna()
        thr_v = DOF_THRESHOLDS[col]
        return MotionTimeSeries(
            vessel_id=vessel_id, dof=col, unit=unit,
            series=[TimePoint(t=t.to_pydatetime(), value=round(float(v), 4)) for t, v in s.items()],
            thresholds=Thresholds(amber=thr_v["amber"], red=thr_v["red"]),
        )
    return _handler

for _col in DOF_UNITS:
    _dof_route(_col)
