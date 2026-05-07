"""Heatmap page"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from frontend.utils.styles import SHARED_CSS, page_header, apply_layout
from frontend.utils.charts import heatmap_chart
from frontend.utils.api_client import fetch_tensions_full
from backend.core.thresholds import MBL_PER_LINE_N

st.set_page_config(page_title="Heatmap", page_icon="🗺️", layout="wide")
st.markdown(SHARED_CSS, unsafe_allow_html=True)

vessel_id  = st.session_state.get("vessel_id", "SHIP_A_RTM")
forecast_d = st.session_state.get("forecast_d", 5)
history_h  = st.session_state.get("history_h", 24)
n_lines    = st.session_state.get("n_lines", 12)
thr        = st.session_state.get("thresholds", {})
am, rm     = thr.get("am", 55.0), thr.get("rm", 70.0)
now_str    = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")

st.markdown(page_header("🗺️", "Mooring Utilisation Heatmap", f"{vessel_id} · {now_str}"), unsafe_allow_html=True)
st.caption("Green = safe · Amber = caution · Red = critical")

dfL   = fetch_tensions_full(vessel_id, n_lines, history_h, forecast_d)
lcols = [c for c in dfL.columns if c.endswith("_T_N")]

agg = st.radio("Aggregation", ["max", "mean"], horizontal=True)
st.plotly_chart(heatmap_chart(dfL, agg, 370), use_container_width=True)

st.markdown("---")
st.markdown("#### Time-in-Alert Heatmaps")
an = am / 100 * MBL_PER_LINE_N
rn = rm / 100 * MBL_PER_LINE_N
da, dr = {}, {}
for col in lcols:
    s_ = dfL[col]
    da[col] = s_.resample("D").apply(lambda x: int((x >= an).sum()))
    dr[col] = s_.resample("D").apply(lambda x: int((x >= rn).sum()))

ha_col, hr_col = st.columns(2)
for hdf, title, cs, col_ in [
    (pd.DataFrame(da), f"Hours in AMBER (≥{am:.0f}%MBL)", [[0,"#f4f1eb"],[.5,"#fef3c7"],[1,"#f59e0b"]], ha_col),
    (pd.DataFrame(dr), f"Hours in RED (≥{rm:.0f}%MBL)",   [[0,"#f4f1eb"],[.5,"#fee2e2"],[1,"#dc2626"]], hr_col),
]:
    with col_:
        fig_h = go.Figure(go.Heatmap(
            z=hdf.T.values, x=[str(d.date()) for d in hdf.index],
            y=[c.replace("_T_N","") for c in hdf.columns], colorscale=cs,
            colorbar=dict(title="Hrs", tickfont=dict(size=9, color="#6b7280")),
            hovertemplate="Line: %{y}<br>Day: %{x}<br>Hours: %{z}<extra></extra>"))
        fig_h.update_layout(title_text=title, xaxis=dict(tickangle=-30))
        st.plotly_chart(apply_layout(fig_h, 290), use_container_width=True)
