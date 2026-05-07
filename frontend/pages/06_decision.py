import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from frontend.utils.styles import SHARED_CSS, page_header, badge, apply_layout, AMBER_CLR, RED_CLR, OK_CLR
from frontend.utils.api_client import fetch_recommendations, fetch_risk, fetch_env_full, fetch_tensions_full
from backend.services.alert_engine import build_kpis

st.set_page_config(page_title="Decision", page_icon="📋", layout="wide")
st.markdown(SHARED_CSS, unsafe_allow_html=True)

vessel_id  = st.session_state.get("vessel_id", "SHIP_A_RTM")
forecast_d = st.session_state.get("forecast_d", 5)
history_h  = st.session_state.get("history_h", 24)
n_lines    = st.session_state.get("n_lines", 12)
thr        = st.session_state.get("thresholds", {})
aw, rw     = thr.get("aw", 15.0), thr.get("rw", 20.0)
ah, rh     = thr.get("ah",  3.0), thr.get("rh",  4.0)
ac, rc     = thr.get("ac",  1.0), thr.get("rc",  1.5)
am, rm     = thr.get("am", 55.0), thr.get("rm", 70.0)
now_str    = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")

st.markdown(page_header("📋", "Operational Action Card & Decision Support", f"{vessel_id} · {now_str}"), unsafe_allow_html=True)

env  = fetch_env_full(vessel_id, history_h, forecast_d)
tens = fetch_tensions_full(vessel_id, n_lines, history_h, forecast_d)
kpis = build_kpis(env, tens)

# ── Recommendations ───────────────────────────────────────────────────────────
st.markdown("### AI-Assisted Recommendations")
recs_data = fetch_recommendations(vessel_id, 6)
if recs_data and recs_data.get("recommendations"):
    for r in recs_data["recommendations"]:
        pri_badge = {"HIGH": "badge-red", "MEDIUM": "badge-amber", "LOW": "badge-ok"}.get(r["priority"], "badge-ok")
        signals   = " · ".join(r.get("supporting_signals", []))
        st.markdown(f"""<div class='panel-card'>
        <span class="{pri_badge}">{r["priority"]}</span>
        &nbsp;<strong style='color:#1c1c2e'>{r["domain"].upper()}</strong>
        <br><span style='font-size:0.9rem;color:#374151;margin-top:4px;display:block'>{r["action"]}</span>
        <span style='font-size:0.72rem;color:#9ca3af'>Confidence: {r["confidence"]*100:.0f}% · {signals}</span>
        </div>""", unsafe_allow_html=True)
else:
    st.success("✅ All parameters nominal — no active recommendations.")

st.markdown("---")

# ── Risk gauge + breakdown ────────────────────────────────────────────────────
risk_data = fetch_risk(vessel_id)
if risk_data:
    st.markdown("### Composite Risk Analysis")
    r1, r2 = st.columns([1, 2])
    with r1:
        score = risk_data["risk_score"]
        label = risk_data["risk_label"]
        color = RED_CLR if score > 0.65 else (AMBER_CLR if score > 0.35 else OK_CLR)
        fig_g = go.Figure(go.Indicator(
            mode="gauge+number",
            value=round(score * 100, 1),
            title={"text": f"Risk Level: {label}"},
            gauge=dict(
                axis=dict(range=[0, 100]),
                bar=dict(color=color),
                steps=[
                    {"range": [0,  35], "color": "#dcfce7"},
                    {"range": [35, 65], "color": "#fef3c7"},
                    {"range": [65, 100],"color": "#fee2e2"},
                ],
                threshold=dict(line=dict(color="red", width=2), thickness=0.75, value=65),
            ),
        ))
        fig_g.update_layout(paper_bgcolor="rgba(0,0,0,0)", height=240,
                             font=dict(family="DM Sans"), margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_g, use_container_width=True)
    with r2:
        bd = risk_data.get("breakdown", {})
        fig_b = go.Figure(go.Bar(
            x=list(bd.values()), y=list(bd.keys()), orientation="h",
            marker_color=[RED_CLR if v > 0.65 else (AMBER_CLR if v > 0.35 else OK_CLR) for v in bd.values()],
            text=[f"{v*100:.0f}%" for v in bd.values()], textposition="outside",
        ))
        fig_b.update_layout(title_text="Risk Breakdown by Domain", xaxis=dict(range=[0, 1.1]))
        st.plotly_chart(apply_layout(fig_b, 240), use_container_width=True)

st.markdown("---")

# ── Environmental alerts next 24h ─────────────────────────────────────────────
st.markdown("### Environmental Alerts — Next 24 h")
now_ = pd.Timestamp.now(tz="UTC")
f24  = env[env.index >= now_].iloc[:24]
s1, s2 = st.columns(2)
with s1:
    for p, l, u, a_, r_ in [("wind_ms","Wind","m/s",aw,rw), ("hs_m","Wave Height","m",ah,rh), ("cur_ms","Current","m/s",ac,rc)]:
        mx  = f24[p].max(); pa = (f24[p] >= a_).mean()*100; pr = (f24[p] >= r_).mean()*100
        from backend.services.alert_engine import classify
        b   = badge({0:"OK",1:"AMBER",2:"RED"}[classify(mx, a_, r_)])
        st.markdown(f"""<div class='panel-card'>{b} &nbsp;<strong style='color:#1c1c2e'>{l}</strong><br>
        <span style='font-family:DM Mono,monospace;font-size:0.82rem;color:#1c1c2e'>Max: {mx:.2f} {u}</span>
        &nbsp;&nbsp;<span style='font-size:0.74rem;color:#6b7280'>AMBER: {pa:.0f}% · RED: {pr:.0f}% of hours</span>
        </div>""", unsafe_allow_html=True)

# ── Log action form ───────────────────────────────────────────────────────────
with s2:
    st.markdown("#### Log Operator Action")
    with st.form("action_form"):
        action_code = st.selectbox("Action", ["EASE_LINE","TIGHTEN_LINE","ISSUE_ADVISORY","ABORT_DOCKING","ROUTINE_CHECK"])
        operator_id = st.text_input("Operator ID", value="ops_user")
        line_id     = st.text_input("Line ID (optional)", value="")
        notes       = st.text_area("Notes", height=80)
        submitted   = st.form_submit_button("Log Action")
        if submitted:
            from frontend.utils.api_client import post_action
            result = post_action(vessel_id, action_code, operator_id, line_id or None, notes or None)
            if result:
                st.success(f"✅ Action logged: `{result.get('action_id','—')}`")
            else:
                st.warning("Action logged locally (API not reachable)")

st.markdown("---")
st.markdown("#### Summary Statistics — Full Forecast")
rows = []
for p, l, u, a_, r_ in [("wind_ms","Wind","m/s",aw,rw), ("hs_m","Hs","m",ah,rh), ("cur_ms","Current","m/s",ac,rc)]:
    s_ = env[p].dropna()
    rows.append({"Parameter":f"{l} [{u}]", "Min":f"{s_.min():.2f}", "Mean":f"{s_.mean():.2f}",
                 "Max":f"{s_.max():.2f}", "AMBER":f"{a_:.1f}", "RED":f"{r_:.1f}",
                 "% AMBER":f"{(s_>=a_).mean()*100:.1f}%", "% RED":f"{(s_>=r_).mean()*100:.1f}%"})
import pandas as pd
st.dataframe(pd.DataFrame(rows).set_index("Parameter"), use_container_width=True)
