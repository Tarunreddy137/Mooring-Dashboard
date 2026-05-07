import sys, os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import streamlit as st

# ── MUST be the very first Streamlit call ─────────────────────────────────────
st.set_page_config(
    page_title="Mooring Dashboard",
    page_icon="⚓",
    layout="wide",
    initial_sidebar_state="expanded",
)

import time
import pandas as pd
from frontend.utils.styles import SHARED_CSS, badge, page_header
from frontend.utils.api_client import fetch_env_full, fetch_tensions_full
from backend.services.alert_engine import build_kpis

st.markdown(SHARED_CSS, unsafe_allow_html=True)

SHIPS = {
    "SHIP A — Rotterdam": dict(id="SHIP_A_RTM", lat=51.95, lon=4.05,   berth_heading_deg=90.0,  water_depth_m=15.0),
    "SHIP B — Singapore": dict(id="SHIP_B_SGP", lat=1.264, lon=103.84, berth_heading_deg=270.0, water_depth_m=18.0),
}
JETTYS = {
    "Jetty Rotterdam 01": "JTY_ROT_01",
    "Jetty Singapore 01": "JTY_SGP_01",
}

with st.sidebar:
    st.markdown("""
    <div style='padding:16px 0 8px 0'>
      <div style='font-family:Cormorant Garamond,serif;font-size:1.3rem;
           color:#f0a500;font-weight:700;letter-spacing:-0.01em'>⚓ Mooring Ops</div>
      <div style='font-family:JetBrains Mono,monospace;font-size:0.62rem;
           color:rgba(240,165,0,0.45);letter-spacing:0.1em;margin-top:2px'>
           OPERATIONS CENTRE</div>
    </div>""", unsafe_allow_html=True)
    st.markdown("<hr style='border-color:rgba(240,165,0,0.15);margin:4px 0 12px'>", unsafe_allow_html=True)

    st.markdown("<p style='color:#64748b;font-size:0.7rem;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:6px'>Vessel</p>", unsafe_allow_html=True)
    ship_key  = st.selectbox("Vessel / Berth", list(SHIPS.keys()), label_visibility="collapsed")
    ship      = SHIPS[ship_key]

    st.markdown("<p style='color:#64748b;font-size:0.7rem;text-transform:uppercase;letter-spacing:0.1em;margin:10px 0 6px'>Jetty</p>", unsafe_allow_html=True)
    jetty_key = st.selectbox("Jetty", list(JETTYS.keys()), label_visibility="collapsed")
    jetty_id  = JETTYS[jetty_key]

    st.markdown("<hr style='border-color:rgba(240,165,0,0.1);margin:14px 0'>", unsafe_allow_html=True)
    st.markdown("<p style='color:#f0a500;font-size:0.72rem;font-weight:600;letter-spacing:0.08em;text-transform:uppercase'>Forecast Settings</p>", unsafe_allow_html=True)
    fd = st.slider("Forecast window (days)", 1, 7, 5)
    hh = st.slider("History window (hours)", 6, 72, 24)
    nl = st.slider("Mooring lines", 4, 20, 12)

    st.markdown("<hr style='border-color:rgba(240,165,0,0.1);margin:14px 0'>", unsafe_allow_html=True)
    st.markdown("<p style='color:#f0a500;font-size:0.72rem;font-weight:600;letter-spacing:0.08em;text-transform:uppercase'>Alert Thresholds</p>", unsafe_allow_html=True)
    aw = st.number_input("Wind AMBER (m/s)", 5.0, 30.0, 15.0, step=0.5)
    rw = st.number_input("Wind RED (m/s)",   5.0, 35.0, 20.0, step=0.5)
    ah = st.number_input("Hs AMBER (m)",     0.5,  8.0,  3.0, step=0.1)
    rh = st.number_input("Hs RED (m)",       0.5, 10.0,  4.0, step=0.1)
    ac = st.number_input("Current AMBER (m/s)", 0.1, 3.0, 1.0, step=0.1)
    rc = st.number_input("Current RED (m/s)",   0.1, 4.0, 1.5, step=0.1)
    am = st.number_input("Tension AMBER (%MBL)", 20.0, 90.0, 55.0, step=1.0)
    rm = st.number_input("Tension RED (%MBL)",   20.0, 99.0, 70.0, step=1.0)

    st.markdown("<hr style='border-color:rgba(240,165,0,0.1);margin:14px 0'>", unsafe_allow_html=True)
    auto_refresh = st.toggle("🔄 Auto-refresh (5 min)", False)
    if st.button("🔃 Refresh Now", use_container_width=True):
        st.cache_data.clear(); st.rerun()

    # Navigation links
    st.markdown("<hr style='border-color:rgba(240,165,0,0.1);margin:14px 0'>", unsafe_allow_html=True)
    st.markdown("<p style='color:#f0a500;font-size:0.72rem;font-weight:600;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:8px'>Navigation</p>", unsafe_allow_html=True)
    pages = [
        ("🌍", "Environment",  "01_environment"),
        ("🚢", "Mooring",      "02_motion"),
        ("⛓️", "Tensions",     "03_tensions"),
        ("🗺️", "Heatmap",      "04_heatmap"),
        ("🛳️", "Docking",      "05_docking"),
        ("📋", "Decision",     "06_decision"),
        ("🏗️", "Jetty Ops",    "07_jetty"),
    ]
    for icon, name, _ in pages:
        st.markdown(f"""<div style='padding:6px 10px;border-radius:8px;margin-bottom:2px;
        background:rgba(255,255,255,0.04);border:1px solid rgba(240,165,0,0.08)'>
        <span style='font-size:0.85rem;color:#c8c4b8'>{icon} {name}</span></div>""",
        unsafe_allow_html=True)

    st.markdown(f"""<div style='font-size:0.62rem;color:rgba(200,196,184,0.35);
    line-height:1.9;margin-top:14px;font-family:JetBrains Mono,monospace;
    border-top:1px solid rgba(240,165,0,0.08);padding-top:10px'>
    {ship['id']}<br>{ship['lat']:.3f}°N · {ship['lon']:.3f}°E<br>
    Berth {ship['berth_heading_deg']:.0f}° · depth {ship['water_depth_m']:.0f} m
    </div>""", unsafe_allow_html=True)

# Persist to session_state
st.session_state["vessel_id"]  = ship["id"]
st.session_state["jetty_id"]   = jetty_id
st.session_state["forecast_d"] = fd
st.session_state["history_h"]  = hh
st.session_state["n_lines"]    = nl
st.session_state["thresholds"] = dict(aw=aw, rw=rw, ah=ah, rh=rh, ac=ac, rc=rc, am=am, rm=rm)

with st.spinner("Loading data…"):
    env  = fetch_env_full(ship["id"], hh, fd)
    tens = fetch_tensions_full(ship["id"], nl, hh, fd)
    kpis = build_kpis(env, tens)

now_str = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")
st.markdown(page_header("⚓", "Mooring Operations Dashboard",
    f"{ship['id']} · {ship['lat']:.3f}°N {ship['lon']:.3f}°E · Updated {now_str}"),
    unsafe_allow_html=True)

k1,k2,k3,k4,k5,k6,k7,k8 = st.columns(8)
with k1: st.metric("💨 Wind",        f"{kpis['wind_ms']:.1f} m/s",  f"Gust {kpis['wind_gust_ms']:.1f}")
with k2: st.metric("🌊 Hs",          f"{kpis['hs_m']:.2f} m",        f"Tp {kpis['tp_s']:.1f} s")
with k3: st.metric("🌀 Current",     f"{kpis['cur_ms']:.2f} m/s")
with k4: st.metric("📈 Sea Level",   f"{kpis['sea_level_m']:.2f} m")
with k5: st.metric("⛓️ Max Tension", f"{kpis['max_t_pct']:.1f}%MBL", kpis['max_t_line'])
for col, (lbl, lvl) in zip([k6, k7, k8],
    [("Wind", kpis["wind_status"]), ("Waves", kpis["hs_status"]), ("Mooring", kpis["t_status"])]):
    with col:
        st.markdown(f"""<div style='margin-top:4px'>
        <div style='font-size:0.65rem;color:#94a3b8;text-transform:uppercase;
                    letter-spacing:0.09em;font-family:JetBrains Mono,monospace;margin-bottom:6px'>{lbl}</div>
        {badge(lvl)}</div>""", unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)
st.info("👈 Use the sidebar to switch vessel / jetty, adjust thresholds, and navigate to domain pages.")

if auto_refresh:
    time.sleep(300); st.rerun()
