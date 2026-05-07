import streamlit as st
import pandas as pd
from frontend.utils.styles import SHARED_CSS, page_header
from frontend.utils.charts import dof_grid, overlay_chart
from frontend.utils.api_client import fetch_motion_full

st.set_page_config(page_title="6DOF Motion", page_icon="🚢", layout="wide")
st.markdown(SHARED_CSS, unsafe_allow_html=True)

vessel_id  = st.session_state.get("vessel_id", "SHIP_A_RTM")
forecast_d = st.session_state.get("forecast_d", 5)
history_h  = st.session_state.get("history_h", 24)
now_str    = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")

st.markdown(page_header("🚢", "6DOF Vessel Motion Response", f"{vessel_id} · {now_str}"), unsafe_allow_html=True)

motion = fetch_motion_full(vessel_id, history_h, forecast_d)

st.caption("Mass-spring-damper ROM driven by wind, wave and current forcing. Dashed lines show AMBER / RED operational limits.")
st.plotly_chart(dof_grid(motion, 510), use_container_width=True)

st.markdown("---")
st.markdown("#### Daily Overlay — Select DOF")
DOF_META = {
    "surge_m":   ("Surge",  "m",   0.5, 1.0),
    "sway_m":    ("Sway",   "m",   0.3, 0.8),
    "heave_m":   ("Heave",  "m",   0.4, 0.8),
    "roll_deg":  ("Roll",   "°",   3.0, 6.0),
    "pitch_deg": ("Pitch",  "°",   2.0, 4.0),
    "yaw_deg":   ("Yaw",    "°",   1.0, 2.5),
}
dsel = st.selectbox("Degree of Freedom", list(DOF_META.keys()),
    format_func=lambda x: DOF_META[x][0])
lbl, unit, am, rd = DOF_META[dsel]
st.plotly_chart(overlay_chart(motion[dsel], f"{lbl} Motion", f"{lbl} [{unit}]", am, rd, h=320),
    use_container_width=True)

st.markdown("---")
st.markdown("#### Current Motion Snapshot")
now = pd.Timestamp.now(tz="UTC")
snap = motion[motion.index <= now].iloc[-1] if (motion.index <= now).any() else motion.iloc[0]
cols = st.columns(6)
for col, (k, (l, u, _, _)) in zip(cols, DOF_META.items()):
    with col:
        st.metric(f"{l} [{u}]", f"{snap[k]:.3f}")
