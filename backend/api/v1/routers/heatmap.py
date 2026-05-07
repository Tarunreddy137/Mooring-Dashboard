"""
Heatmap router
"""
from fastapi import APIRouter, Query
import pandas as pd
from backend.services.data_generator import get_tensions
from backend.core.thresholds import MBL_PER_LINE_N
from backend.api.v1.models.models import HeatmapResponse

router = APIRouter(prefix="/heatmap", tags=["Heatmap"])


def _build_heatmap(vessel_id: str, n_lines: int, agg: str, unit: str,
                   history_h: int, forecast_d: int) -> HeatmapResponse:
    df = get_tensions(vessel_id, n_lines, history_h, forecast_d)
    cols = [c for c in df.columns if c.endswith("_T_N")]
    daily = df[cols].resample("D").max() if agg == "max" else df[cols].resample("D").mean()
    divisor = MBL_PER_LINE_N / 100 if unit == "pct_mbl" else 1.0
    matrix = [[round(float(v) / divisor, 2) for v in row] for _, row in daily.iterrows()]
    return HeatmapResponse(
        vessel_id=vessel_id, type="stress", agg=agg, unit=unit,
        days=[str(d.date()) for d in daily.index],
        lines=[c.replace("_T_N", "") for c in cols],
        matrix=matrix,
    )


@router.get("/stress", response_model=HeatmapResponse, summary="Stress utilisation heatmap")
def heatmap_stress(
    vessel_id: str = Query(...),
    n_lines: int = Query(12),
    agg: str = Query("max", pattern="^(max|mean)$"),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    return _build_heatmap(vessel_id, n_lines, agg, "pct_mbl", history_h, forecast_d)


@router.get("/load", response_model=HeatmapResponse, summary="Load heatmap (kN)")
def heatmap_load(
    vessel_id: str = Query(...),
    n_lines: int = Query(12),
    agg: str = Query("mean", pattern="^(max|mean)$"),
    history_h: int = Query(24),
    forecast_d: int = Query(7),
):
    return _build_heatmap(vessel_id, n_lines, agg, "kN", history_h, forecast_d)


@router.get("/temperature", response_model=HeatmapResponse, summary="Temperature heatmap placeholder")
def heatmap_temperature(vessel_id: str = Query(...), n_lines: int = Query(12)):
    return _build_heatmap(vessel_id, n_lines, "max", "pct_mbl", 24, 7)
