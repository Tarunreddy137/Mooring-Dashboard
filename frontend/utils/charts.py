"""Reusable Plotly chart builders used across all frontend pages."""
from __future__ import annotations
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from frontend.utils.styles import (
    PLOTLY_LAYOUT, PALETTE, AMBER_CLR, RED_CLR, OK_CLR, apply_layout
)
from backend.core.thresholds import MBL_PER_LINE_N, AMBER_T_FRAC, RED_T_FRAC


# ── Time-series ───────────────────────────────────────────────────────────────

def ts_chart(env: pd.DataFrame, col: str, title: str, ylabel: str,
             amber: float | None = None, red: float | None = None, h: int = 265) -> go.Figure:
    s = env[col].dropna()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=s.index, y=s.values, mode="lines",
        line=dict(color="#1c1c2e", width=2), fill="tozeroy",
        fillcolor="rgba(28,28,46,0.05)", name=col))
    now = pd.Timestamp.now(tz="UTC")
    fig.add_shape(type="line", x0=now.isoformat(), x1=now.isoformat(),
        y0=0, y1=1, yref="paper", line=dict(color="#9ca3af", width=1.2, dash="dot"))
    if amber:
        fig.add_hline(y=amber, line_dash="dash", line_color=AMBER_CLR, line_width=1.5,
            annotation_text="AMBER", annotation_position="top right",
            annotation_font=dict(color=AMBER_CLR, size=9))
    if red:
        fig.add_hline(y=red, line_dash="dash", line_color=RED_CLR, line_width=1.5,
            annotation_text="RED", annotation_position="top right",
            annotation_font=dict(color=RED_CLR, size=9))
    fig.update_layout(title_text=title, yaxis_title=ylabel, showlegend=False)
    return apply_layout(fig, h)


# ── Daily overlay ─────────────────────────────────────────────────────────────

def overlay_chart(series: pd.Series, title: str, ylabel: str,
                  amber: float | None = None, red: float | None = None,
                  inv: bool = False, h: int = 300) -> go.Figure:
    s = series.dropna().sort_index()
    if not len(s):
        return apply_layout(go.Figure(), h)
    dates = sorted(set(s.index.normalize().unique()))
    fig = go.Figure()
    for i, d in enumerate(dates):
        seg = s[(s.index >= d) & (s.index < d + pd.Timedelta(days=1))]
        if not len(seg): continue
        x = [t.hour + t.minute / 60 for t in seg.index]
        y = seg.to_numpy(float)
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines", name=str(d.date()),
            line=dict(color=PALETTE[i % len(PALETTE)], width=1.8),
            hovertemplate=f"<b>{d.date()}</b><br>Hour %{{x:.1f}}: %{{y:.3f}}<extra></extra>"))
    if amber:
        fig.add_hline(y=amber, line_dash="dash", line_color=AMBER_CLR, line_width=1.5,
            annotation_text="AMBER", annotation_font=dict(color=AMBER_CLR, size=9))
    if red:
        fig.add_hline(y=red, line_dash="dash", line_color=RED_CLR, line_width=1.5,
            annotation_text="RED", annotation_font=dict(color=RED_CLR, size=9))
    if amber and red:
        hi = max(float(s.max()), red) * 1.1
        fig.add_hrect(y0=amber, y1=red, fillcolor=AMBER_CLR, opacity=0.05, line_width=0)
        fig.add_hrect(y0=red,   y1=hi,  fillcolor=RED_CLR,   opacity=0.05, line_width=0)
    fig.update_layout(title_text=title,
        xaxis=dict(title="Hour of day [0–24]", range=[0, 24], dtick=4),
        yaxis_title=ylabel, legend=dict(x=1.01, y=1, xanchor="left"))
    return apply_layout(fig, h)


# ── Wind / wave rose ──────────────────────────────────────────────────────────

def wind_rose(dir_deg: np.ndarray, speed: np.ndarray, title: str = "Rose", h: int = 310) -> go.Figure:
    edges = np.linspace(0, 360, 17); ctrs = 0.5 * (edges[:-1] + edges[1:])
    sbins  = [0, 5, 10, 15, 20, 100]
    colors = ["#bfdbfe", "#60a5fa", "#2563eb", "#1d4ed8", "#1e3a8a"]
    labels = ["0–5", "5–10", "10–15", "15–20", "20+"]
    fig = go.Figure()
    for lo, hi_s, clr, lbl in zip(sbins, sbins[1:], colors, labels):
        mask = (speed >= lo) & (speed < hi_s)
        cnts = np.array([((dir_deg >= edges[i]) & (dir_deg < edges[i + 1]) & mask).sum()
                          for i in range(16)], float)
        fig.add_trace(go.Barpolar(r=cnts, theta=ctrs, width=22.5,
            name=f"{lbl} m/s", marker_color=clr, opacity=0.88))
    fig.update_layout(
        title_text=title,
        polar=dict(radialaxis=dict(showticklabels=False, gridcolor="#ddd8ce"),
                   angularaxis=dict(direction="clockwise", rotation=90, gridcolor="#ddd8ce"),
                   bgcolor="#ffffff"),
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(x=1.05, y=0.5, font=dict(size=9, color="#374151")),
        font=dict(family="DM Sans", color="#374151"),
        height=h, margin=dict(l=20, r=80, t=36, b=20))
    return fig


# ── 6DOF grid ─────────────────────────────────────────────────────────────────

def dof_grid(motion: pd.DataFrame, h: int = 500) -> go.Figure:
    dofs = [("surge_m","Surge","m",0.5,1.0), ("sway_m","Sway","m",0.3,0.8),
            ("heave_m","Heave","m",0.4,0.8), ("roll_deg","Roll","°",3,6),
            ("pitch_deg","Pitch","°",2,4),   ("yaw_deg","Yaw","°",1,2.5)]
    fig = make_subplots(rows=2, cols=3, subplot_titles=[d[1] for d in dofs],
                        vertical_spacing=0.16, horizontal_spacing=0.08)
    now = pd.Timestamp.now(tz="UTC")
    for idx, (col, lbl, unit, am, rd) in enumerate(dofs):
        r, c = divmod(idx, 3); r += 1; c += 1
        s = motion[col].dropna()
        fig.add_trace(go.Scatter(x=s.index, y=s.values, mode="lines", name=lbl,
            line=dict(color=PALETTE[idx % len(PALETTE)], width=1.8), showlegend=False), row=r, col=c)
        fig.add_hline(y=am, line_dash="dash", line_color=AMBER_CLR, line_width=1, row=r, col=c)
        fig.add_hline(y=rd, line_dash="dash", line_color=RED_CLR,   line_width=1, row=r, col=c)
        fig.add_shape(type="line", x0=now.isoformat(), x1=now.isoformat(), y0=0, y1=1,
            yref="paper", line=dict(color="#9ca3af", width=1, dash="dot"), row=r, col=c)
        fig.update_yaxes(title_text=unit, gridcolor="#f0ede6", tickfont=dict(color="#6b7280"), row=r, col=c)
        fig.update_xaxes(gridcolor="#f0ede6", tickfont=dict(color="#6b7280"), row=r, col=c)
    fig.update_layout(**PLOTLY_LAYOUT, height=h, title_text="6DOF Vessel Motion Response (ROM)")
    for ann in fig.layout.annotations:
        ann.font = dict(family="DM Sans", size=12, color="#1c1c2e")
    return fig


# ── Tensions ──────────────────────────────────────────────────────────────────

def tension_timeline(dfL: pd.DataFrame, top_n: int = 6, h: int = 370) -> go.Figure:
    cols = [c for c in dfL.columns if c.endswith("_T_N")]
    if not cols: return go.Figure()
    top = dfL[cols].mean().sort_values(ascending=False).index[:top_n]
    now = pd.Timestamp.now(tz="UTC")
    fig = go.Figure()
    for i, col in enumerate(top):
        s = dfL[col] / 1e3
        fig.add_trace(go.Scatter(x=s.index, y=s.values, mode="lines",
            name=col.replace("_T_N", ""), line=dict(color=PALETTE[i % len(PALETTE)], width=1.8)))
    fig.add_hline(y=AMBER_T_FRAC * MBL_PER_LINE_N / 1e3, line_dash="dash", line_color=AMBER_CLR, line_width=1.5,
        annotation_text=f"AMBER {AMBER_T_FRAC*100:.0f}%MBL", annotation_font=dict(color=AMBER_CLR, size=9))
    fig.add_hline(y=RED_T_FRAC * MBL_PER_LINE_N / 1e3, line_dash="dash", line_color=RED_CLR, line_width=1.5,
        annotation_text=f"RED {RED_T_FRAC*100:.0f}%MBL", annotation_font=dict(color=RED_CLR, size=9))
    fig.add_shape(type="line", x0=now.isoformat(), x1=now.isoformat(), y0=0, y1=1, yref="paper",
        line=dict(color="#9ca3af", width=1.2, dash="dot"))
    fig.update_layout(title_text=f"Top-{top_n} Mooring Line Tensions",
        yaxis_title="Tension [kN]", legend=dict(x=1.01, y=1, xanchor="left"))
    return apply_layout(fig, h)


def heatmap_chart(dfL: pd.DataFrame, metric: str = "max", h: int = 340) -> go.Figure:
    cols = [c for c in dfL.columns if c.endswith("_T_N")]
    if not cols: return go.Figure()
    daily = dfL[cols].resample("D").max() if metric == "max" else dfL[cols].resample("D").mean()
    pct   = daily / MBL_PER_LINE_N * 100
    pct.columns = [c.replace("_T_N", "") for c in pct.columns]
    fig = go.Figure(go.Heatmap(
        z=pct.T.values, x=[str(d.date()) for d in daily.index], y=list(pct.columns),
        colorscale=[[0,"#dcfce7"],[AMBER_T_FRAC,"#fef3c7"],[RED_T_FRAC,"#fee2e2"],[1,"#991b1b"]],
        zmin=0, zmax=100,
        colorbar=dict(title=dict(text="%MBL", font=dict(size=10, color="#374151")),
                      ticksuffix="%", tickfont=dict(size=9, color="#6b7280")),
        hovertemplate="Line: %{y}<br>Day: %{x}<br>%MBL: %{z:.1f}%<extra></extra>"))
    fig.update_layout(title_text=f"Utilisation — {metric.title()} %MBL per Line × Day",
        xaxis=dict(title="Day", tickangle=-35), yaxis_title="Line")
    return apply_layout(fig, h)


# ── Docking bar ───────────────────────────────────────────────────────────────

def dock_bar(dock_df: pd.DataFrame, h: int = 125) -> go.Figure:
    fig = go.Figure()
    for lvl, (clr, lbl, op) in {0: (OK_CLR,"OK",.7), 1: (AMBER_CLR,"AMBER",.85), 2: (RED_CLR,"RED",.9)}.items():
        seg = dock_df[dock_df["dock_level"] == lvl]
        if not len(seg): continue
        fig.add_trace(go.Bar(x=seg.index, y=[1] * len(seg), name=lbl,
            marker=dict(color=clr, opacity=op), width=3_600_000,
            hovertemplate=f"<b>{lbl}</b><br>%{{x}}<extra></extra>"))
    fig.update_layout(barmode="stack",
        title_text="Docking Feasibility Timeline — OK / AMBER / RED",
        yaxis=dict(showticklabels=False, range=[0, 1.1]), xaxis_title="Time (UTC)",
        legend=dict(orientation="h", x=0.5, xanchor="center", y=1.25))
    return apply_layout(fig, h)
