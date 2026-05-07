import streamlit as st
import pandas as pd
from frontend.utils.styles import SHARED_CSS, page_header
from frontend.utils.charts import ts_chart, overlay_chart, wind_rose
from frontend.utils.api_client import fetch_env_full

st.set_page_config(page_title="Environment", page_icon="🌍", layout="wide")
st.markdown(SHARED_CSS, unsafe_allow_html=True)

vessel_id  = st.session_state.get("vessel_id", "SHIP_A_RTM")
forecast_d = st.session_state.get("forecast_d", 5)
history_h  = st.session_state.get("history_h", 24)
thr        = st.session_state.get("thresholds", {})
aw, rw     = thr.get("aw", 15.0), thr.get("rw", 20.0)
ah, rh     = thr.get("ah",  3.0), thr.get("rh",  4.0)
ac, rc     = thr.get("ac",  1.0), thr.get("rc",  1.5)

now_str = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")
st.markdown(page_header("🌍", "Environmental Forcing", f"{vessel_id} · {now_str}"), unsafe_allow_html=True)

env = fetch_env_full(vessel_id, history_h, forecast_d)

st.markdown("### Full Forecast Time-Series")
left, right = st.columns([2, 1])
with left:
    c1, c2 = st.columns(2)
    with c1: st.plotly_chart(ts_chart(env, "wind_ms",      "Wind Speed",       "m/s", aw, rw), use_container_width=True)
    with c2: st.plotly_chart(ts_chart(env, "wind_gust_ms", "Wind Gust",        "m/s", aw*1.2, rw*1.2), use_container_width=True)
    c3, c4 = st.columns(2)
    with c3: st.plotly_chart(ts_chart(env, "hs_m",         "Wave Height Hs",   "m",   ah, rh), use_container_width=True)
    with c4: st.plotly_chart(ts_chart(env, "tp_s",         "Peak Period Tp",   "s"),  use_container_width=True)
    c5, c6 = st.columns(2)
    with c5: st.plotly_chart(ts_chart(env, "cur_ms",       "Current Speed",    "m/s", ac, rc), use_container_width=True)
    with c6: st.plotly_chart(ts_chart(env, "sea_level_m",  "Sea Level (MSL)",  "m"),  use_container_width=True)
with right:
    st.plotly_chart(wind_rose(env["wind_dir_from_deg"].values, env["wind_ms"].values, "Wind Rose"), use_container_width=True)
    st.plotly_chart(wind_rose(env["wave_dir_from_deg"].values, env["hs_m"].values,    "Wave Rose"), use_container_width=True)

st.markdown("---")
st.markdown("### Daily Overlays (0–24 h)")
st.caption("Each coloured line = one calendar day, mapped to hours 0–24.")

PARAMS = {
    "wind_ms":      ("Wind Speed",       "m/s", aw, rw),
    "hs_m":         ("Wave Height Hs",   "m",   ah, rh),
    "cur_ms":       ("Current Speed",    "m/s", ac, rc),
    "sea_level_m":  ("Sea Level",        "m",   None, None),
    "tp_s":         ("Peak Period",      "s",   None, None),
    "wind_gust_ms": ("Wind Gust",        "m/s", aw*1.2, rw*1.2),
    "temperature_c":("Temperature",      "°C",  None, None),
    "humidity_pct": ("Humidity",         "%",   None, None),
}
psel = st.selectbox("Parameter", list(PARAMS.keys()),
    format_func=lambda x: PARAMS[x][0])
lbl, unit, a0, r0 = PARAMS[psel]
st.plotly_chart(overlay_chart(env[psel], lbl, f"{lbl} [{unit}]", a0, r0, h=350), use_container_width=True)

st.markdown("---")
st.markdown("#### Quick Grid — All Parameters")
grid1 = st.columns(3)
grid2 = st.columns(3)
params_row1 = [("wind_ms","Wind Speed","m/s",aw,rw), ("hs_m","Wave Height","m",ah,rh), ("cur_ms","Current","m/s",ac,rc)]
params_row2 = [("sea_level_m","Sea Level","m",None,None), ("tp_s","Peak Period","s",None,None), ("wind_gust_ms","Wind Gust","m/s",aw*1.2,rw*1.2)]
for col, (p, l, u, a_, r_) in zip(grid1, params_row1):
    with col: st.plotly_chart(overlay_chart(env[p], l, f"{l} [{u}]", a_, r_, h=240), use_container_width=True)
for col, (p, l, u, a_, r_) in zip(grid2, params_row2):
    with col: st.plotly_chart(overlay_chart(env[p], l, f"{l} [{u}]", a_, r_, h=240), use_container_width=True)
