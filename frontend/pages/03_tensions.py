import streamlit as st
import pandas as pd
from frontend.utils.styles import SHARED_CSS, page_header, badge
from frontend.utils.charts import tension_timeline, heatmap_chart, overlay_chart
from frontend.utils.api_client import fetch_tensions_full
from backend.core.thresholds import MBL_PER_LINE_N, AMBER_T_FRAC, RED_T_FRAC

st.set_page_config(page_title="Tensions", page_icon="⛓️", layout="wide")
st.markdown(SHARED_CSS, unsafe_allow_html=True)

vessel_id  = st.session_state.get("vessel_id", "SHIP_A_RTM")
forecast_d = st.session_state.get("forecast_d", 5)
history_h  = st.session_state.get("history_h", 24)
n_lines    = st.session_state.get("n_lines", 12)
thr        = st.session_state.get("thresholds", {})
am         = thr.get("am", 55.0)
rm         = thr.get("rm", 70.0)
now_str    = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")

st.markdown(page_header("⛓️", "Mooring Line Tensions", f"{vessel_id} · {now_str}"), unsafe_allow_html=True)

dfL   = fetch_tensions_full(vessel_id, n_lines, history_h, forecast_d)
lcols = [c for c in dfL.columns if c.endswith("_T_N")]
tn    = min(6, n_lines)

st.plotly_chart(tension_timeline(dfL, tn, 370), use_container_width=True)

st.markdown("---")
tl, tr = st.columns(2)
with tl:
    st.markdown("#### Daily Overlay — Single Line")
    sel   = st.selectbox("Select line", lcols, format_func=lambda x: x.replace("_T_N", ""))
    a_kN  = AMBER_T_FRAC * MBL_PER_LINE_N / 1e3
    r_kN  = RED_T_FRAC   * MBL_PER_LINE_N / 1e3
    st.plotly_chart(overlay_chart(dfL[sel] / 1e3, sel.replace("_T_N","") + " Tension",
        "kN", a_kN, r_kN, h=300), use_container_width=True)

with tr:
    st.markdown("#### Statistics Table (%MBL)")
    pct_df = (dfL[lcols] / MBL_PER_LINE_N * 100)
    stats  = pct_df.describe().T
    stats.index = [c.replace("_T_N","") for c in stats.index]
    stats  = stats[["mean","std","min","25%","50%","75%","max"]].round(1)
    stats.columns = ["Mean","Std","Min","p25","Median","p75","Max"]

    def hi(v):
        try:
            f = float(v)
            if f >= rm: return "color:#dc2626;font-weight:600"
            if f >= am: return "color:#d97706"
        except: pass
        return ""
    st.dataframe(stats.style.map(hi), use_container_width=True, height=320)

st.markdown("---")
st.markdown("### Utilisation Heatmap")
agg = st.radio("Aggregation", ["max", "mean"], horizontal=True)
st.plotly_chart(heatmap_chart(dfL, agg, 370), use_container_width=True)

st.markdown("---")
st.markdown("#### Current Snapshot — All Lines")
now   = pd.Timestamp.now(tz="UTC")
snap  = dfL[dfL.index <= now].iloc[-1] if (dfL.index <= now).any() else dfL.iloc[0]
AMBER_N = AMBER_T_FRAC * MBL_PER_LINE_N
RED_N   = RED_T_FRAC   * MBL_PER_LINE_N
for row_cols in [lcols[i:i+4] for i in range(0, len(lcols), 4)]:
    cols = st.columns(4)
    for col, c in zip(cols, row_cols):
        t_n   = float(snap[c])
        pct   = t_n / MBL_PER_LINE_N * 100
        level = "RED" if t_n >= RED_N else ("AMBER" if t_n >= AMBER_N else "OK")
        with col:
            st.markdown(f"""<div style='display:flex;justify-content:space-between;align-items:center;
            background:#fff;border:1px solid #ddd8ce;border-radius:10px;padding:9px 14px;margin-bottom:6px'>
            {badge(level)} &nbsp;<span style='font-size:0.82rem;font-weight:500'>{c.replace("_T_N","")}</span>
            <span style='font-family:DM Mono,monospace;font-size:0.8rem;color:#374151'>{pct:.1f}%</span>
            </div>""", unsafe_allow_html=True)
