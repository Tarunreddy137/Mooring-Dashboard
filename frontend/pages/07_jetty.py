import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from frontend.utils.styles import SHARED_CSS, page_header, badge, apply_layout, AMBER_CLR, RED_CLR, OK_CLR
from frontend.utils.api_client import fetch_jetty_status, fetch_jetty_load_full, fetch_jetty_alerts
from frontend.utils.charts import ts_chart

st.set_page_config(page_title="Jetty Ops", page_icon="🏗️", layout="wide")
st.markdown(SHARED_CSS, unsafe_allow_html=True)

jetty_id   = st.session_state.get("jetty_id", "JTY_ROT_01")
forecast_d = st.session_state.get("forecast_d", 5)
history_h  = st.session_state.get("history_h", 24)
now_str    = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")

st.markdown(page_header("🏗️", "Jetty Operations", f"{jetty_id} · {now_str}"), unsafe_allow_html=True)

# ── Status ────────────────────────────────────────────────────────────────────
status = fetch_jetty_status(jetty_id)
if status:
    st.markdown("### Berth Status")
    cols = st.columns(len(status.get("berths", [])) + 1)
    with cols[0]:
        st.metric("Structural Alert", status.get("structural_alert", "—"))
    for col, b in zip(cols[1:], status.get("berths", [])):
        with col:
            clr = "#fee2e2" if b["status"] == "OCCUPIED" else "#dcfce7"
            st.markdown(f"""<div style='background:{clr};border:1px solid #ddd8ce;border-radius:10px;
            padding:10px 14px;text-align:center;'>
            <div style='font-size:0.8rem;font-weight:600;color:#1c1c2e'>{b["id"].upper()}</div>
            <div style='font-size:0.72rem;color:#6b7280;margin-top:2px'>{b["status"]}</div>
            <div style='font-size:0.68rem;color:#9ca3af'>{b.get("vessel_id","") or "—"}</div>
            </div>""", unsafe_allow_html=True)

st.markdown("---")

# ── Load time-series ──────────────────────────────────────────────────────────
df = fetch_jetty_load_full(jetty_id, history_h, forecast_d)

st.markdown("### Load Time-Series")
j1, j2 = st.columns(2)
with j1:
    fig_f = go.Figure()
    s = df["fender_load_pct"].dropna()
    fig_f.add_trace(go.Scatter(x=s.index, y=s.values, mode="lines",
        line=dict(color="#1c1c2e", width=2), fill="tozeroy", fillcolor="rgba(28,28,46,0.05)"))
    fig_f.add_hline(y=70, line_dash="dash", line_color=AMBER_CLR, line_width=1.5,
        annotation_text="AMBER 70%", annotation_font=dict(color=AMBER_CLR, size=9))
    fig_f.add_hline(y=90, line_dash="dash", line_color=RED_CLR, line_width=1.5,
        annotation_text="RED 90%", annotation_font=dict(color=RED_CLR, size=9))
    fig_f.update_layout(title_text="Fender Load %", yaxis_title="%", showlegend=False)
    st.plotly_chart(apply_layout(fig_f, 265), use_container_width=True)

with j2:
    fig_b = go.Figure()
    s2 = df["berth_load_t"].dropna()
    fig_b.add_trace(go.Scatter(x=s2.index, y=s2.values, mode="lines",
        line=dict(color="#1565c0", width=2), fill="tozeroy", fillcolor="rgba(21,101,192,0.05)"))
    fig_b.update_layout(title_text="Berth Load [t]", yaxis_title="tonnes", showlegend=False)
    st.plotly_chart(apply_layout(fig_b, 265), use_container_width=True)

st.markdown("---")

# ── Occupancy chart ───────────────────────────────────────────────────────────
st.markdown("### Berth Occupancy")
fig_o = go.Figure()
fig_o.add_trace(go.Scatter(x=df.index, y=df["occupied_berths"].values, mode="lines+markers",
    line=dict(color="#0d9488", width=2), marker=dict(size=3)))
fig_o.update_layout(title_text="Occupied Berths Over Time", yaxis_title="Berths", showlegend=False)
st.plotly_chart(apply_layout(fig_o, 220), use_container_width=True)

st.markdown("---")

# ── Alerts ────────────────────────────────────────────────────────────────────
st.markdown("### Active Alerts")
alerts = fetch_jetty_alerts(jetty_id)
if alerts and alerts.get("alerts"):
    for a in alerts["alerts"]:
        b = badge(a["level"])
        st.markdown(f"""<div class='panel-card'>{b} &nbsp;<strong style='color:#1c1c2e'>{a["type"].upper()}</strong>
        <br><span style='font-size:0.88rem;color:#374151'>{a["message"]}</span>
        <br><span style='font-size:0.72rem;color:#9ca3af'>Since {a["since"]}</span>
        </div>""", unsafe_allow_html=True)
else:
    st.success("✅ No active jetty alerts")
