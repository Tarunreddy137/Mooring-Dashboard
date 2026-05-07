"""
Alert classification and KPI computation.
"""
from __future__ import annotations
import pandas as pd
import numpy as np
from backend.core.thresholds import (
    MBL_PER_LINE_N,
    AMBER_WIND_MS, RED_WIND_MS,
    AMBER_HS_M,    RED_HS_M,
    AMBER_CUR_MS,  RED_CUR_MS,
    AMBER_T_FRAC,  RED_T_FRAC,
)

LEVEL_LABEL = {0: "OK", 1: "AMBER", 2: "RED"}


def classify(val: float, amber: float, red: float, inv: bool = False) -> int:
    """Return 0=OK, 1=AMBER, 2=RED.  inv=True means lower values are worse."""
    if pd.isna(val):
        return 0
    if not inv:
        return 2 if val >= red else (1 if val >= amber else 0)
    return 2 if val <= red else (1 if val <= amber else 0)


def label(level: int) -> str:
    return LEVEL_LABEL.get(level, "OK")


def build_kpis(env: pd.DataFrame, tensions: pd.DataFrame) -> dict:
    now  = pd.Timestamp.now(tz="UTC")
    row  = env[env.index <= now].iloc[-1] if (env.index <= now).any() else env.iloc[0]

    t_cols = [c for c in tensions.columns if c.endswith("_T_N")]
    pct_df = (tensions[t_cols] / MBL_PER_LINE_N * 100) if t_cols else pd.DataFrame()
    max_t_pct = float(pct_df.max().max()) if not pct_df.empty else 0.0
    max_t_line = str(pct_df.max().idxmax()).replace("_T_N", "") if not pct_df.empty else "—"

    return dict(
        wind_ms      = float(row.wind_ms),
        wind_gust_ms = float(row.wind_gust_ms),
        hs_m         = float(row.hs_m),
        tp_s         = float(row.tp_s),
        cur_ms       = float(row.cur_ms),
        sea_level_m  = float(row.sea_level_m),
        max_t_pct    = max_t_pct,
        max_t_line   = max_t_line,
        wind_status  = label(classify(float(row.wind_ms), AMBER_WIND_MS, RED_WIND_MS)),
        hs_status    = label(classify(float(row.hs_m),    AMBER_HS_M,    RED_HS_M)),
        cur_status   = label(classify(float(row.cur_ms),  AMBER_CUR_MS,  RED_CUR_MS)),
        t_status     = label(classify(max_t_pct, AMBER_T_FRAC * 100, RED_T_FRAC * 100)),
    )


def hours_in_alert(series: pd.Series, amber: float, red: float) -> dict:
    return {
        "amber": int((series >= amber).sum()),
        "red":   int((series >= red).sum()),
        "total": len(series),
    }
