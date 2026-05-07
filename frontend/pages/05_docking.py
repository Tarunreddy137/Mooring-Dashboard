import streamlit as st
import pandas as pd
from frontend.utils.styles import SHARED_CSS, page_header
from frontend.utils.charts import dock_bar, overlay_chart
from frontend.utils.api_client import fetch_docking_full, fetch_docking_status

st.set_page_config(page_title="Docking", page_icon="🛳️", layout="wide")
st.markdown(SHARED_CSS, unsafe_allow_html=True)

vessel_id  = st.session_state.get("vessel_id", "SHIP_A_RTM")
forecast_d = st.session_state.get("forecast_d", 5)
history_h  = st.session_state.get("history_h", 24)
now_str    = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")

st.markdown(page_header("🛳️", "Docking Feasibility Assessment", f"{vessel_id} · {now_str}"), unsafe_allow_html=True)

dock  = fetch_docking_full(vessel_id, history_h, forecast_d)
now_  = pd.Timestamp.now(tz="UTC")

st.plotly_chart(dock_bar(dock, 125), use_container_width=True)

st.markdown("---")
d1, d2, d3 = st.columns(3)
with d1: st.plotly_chart(overlay_chart(dock["crosswind_ms"], "|Crosswind|", "|Crosswind| [m/s]", 5.0, 8.0, h=265), use_container_width=True)
with d2: st.plotly_chart(overlay_chart(dock["crosscur_ms"],  "|Crosscurrent|", "|Crosscurrent| [m/s]", 0.4, 0.7, h=265), use_container_width=True)
with d3: st.plotly_chart(overlay_chart(dock["ukc_m"], "Under Keel Clearance", "UKC [m]", 1.5, 0.8, inv=True, h=265), use_container_width=True)

st.markdown("---")
ok_w = dock[(dock.index >= now_) & (dock["dock_level"] == 0)]
if len(ok_w):
    st.success(f"✅ Next OK docking window: **{ok_w.index[0].strftime('%Y-%m-%d %H:%M UTC')}**")
else:
    st.error("🚫 No clear docking windows in forecast period")

st.markdown("##### Next 24 h Forecast Table")
n24 = dock[dock.index >= now_].iloc[:24].copy()
n24["Status"] = n24["dock_level"].map({0: "🟢 OK", 1: "🟡 AMBER", 2: "🔴 RED"})
n24 = n24[["crosswind_ms", "crosscur_ms", "ukc_m", "Status"]].round(2)
n24.columns = ["Crosswind m/s", "Crosscurrent m/s", "UKC m", "Status"]
n24.index = n24.index.strftime("%Y-%m-%d %H:%M")
st.dataframe(n24, use_container_width=True, height=320)
