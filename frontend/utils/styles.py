"""Shared CSS and Plotly layout constants for the Streamlit frontend."""
import plotly.express as px

SHARED_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&family=Playfair+Display:wght@600;700&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f4f1eb; color: #1c1c2e; }
[data-testid="stSidebar"] { background: #1c1c2e !important; border-right: none !important; }
[data-testid="stSidebar"] .stMarkdown p, [data-testid="stSidebar"] label { color: #c8c4b8 !important; }
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3 { color: #f5c442 !important; }
[data-testid="stSidebarNav"] a span { color: #c8c4b8 !important; font-size: 0.88rem !important; }
[data-testid="stSidebarNav"] a:hover { background: rgba(245,196,66,0.12) !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #f5c442 !important; }
h1 { font-family: 'Playfair Display', serif !important; color: #1c1c2e !important; font-size: 2rem !important; font-weight: 700 !important; border-bottom: 2px solid #ddd8ce; padding-bottom: 0.5rem; }
h2 { font-family: 'Playfair Display', serif !important; color: #1c1c2e !important; font-size: 1.35rem !important; }
h3 { font-family: 'DM Sans', sans-serif !important; color: #374151 !important; font-size: 1.05rem !important; font-weight: 600 !important; }
[data-baseweb="tab-list"] { background: #ece9e2 !important; border-radius: 12px !important; border: 1px solid #ddd8ce !important; padding: 4px !important; }
[data-baseweb="tab"] { color: #6b7280 !important; font-weight: 500 !important; border-radius: 8px !important; font-size: 0.82rem !important; padding: 7px 14px !important; }
[aria-selected="true"] { background: #ffffff !important; color: #1c1c2e !important; box-shadow: 0 1px 6px rgba(28,28,46,0.10) !important; }
[data-testid="metric-container"] { background: #ffffff; border: 1px solid #ddd8ce; border-radius: 12px; padding: 14px 18px; box-shadow: 0 1px 8px rgba(28,28,46,0.04); }
[data-testid="stMetricValue"] { font-family: 'DM Mono', monospace !important; font-size: 1.45rem !important; color: #1c1c2e !important; }
[data-testid="stMetricLabel"] { color: #9ca3af !important; font-size: 0.72rem !important; letter-spacing: 0.08em; text-transform: uppercase; font-family: 'DM Mono', monospace !important; }
[data-testid="stMetricDelta"] { font-family: 'DM Mono', monospace !important; font-size: 0.78rem !important; }
.badge-ok    { background:#dcfce7; color:#15803d; border:1px solid #bbf7d0; border-radius:6px; padding:2px 10px; font-family:'DM Mono',monospace; font-size:0.73rem; font-weight:500; }
.badge-amber { background:#fef3c7; color:#92400e; border:1px solid #fde68a; border-radius:6px; padding:2px 10px; font-family:'DM Mono',monospace; font-size:0.73rem; font-weight:500; }
.badge-red   { background:#fee2e2; color:#991b1b; border:1px solid #fecaca; border-radius:6px; padding:2px 10px; font-family:'DM Mono',monospace; font-size:0.73rem; font-weight:500; }
.panel-card  { background: #ffffff; border: 1px solid #ddd8ce; border-radius: 12px; padding: 16px 20px; margin-bottom: 12px; box-shadow: 0 1px 6px rgba(28,28,46,0.04); }
.page-header { background: #1c1c2e; border-radius: 14px; padding: 22px 28px; margin-bottom: 24px; display: flex; align-items: center; gap: 16px; }
.page-header-icon  { font-size: 1.8rem; }
.page-header-title { font-family: 'Playfair Display', serif; font-size: 1.4rem; font-weight: 700; color: #f4f1eb; margin-bottom: 2px; }
.page-header-meta  { font-family: 'DM Mono', monospace; font-size: 0.7rem; color: rgba(200,196,184,0.55); letter-spacing: 0.06em; }
[data-testid="stPlotlyChart"] { background: #ffffff; border: 1px solid #ddd8ce; border-radius: 12px; padding: 4px; box-shadow: 0 1px 6px rgba(28,28,46,0.04); }
.stButton > button { background: #1c1c2e !important; color: #f4f1eb !important; border: none !important; border-radius: 10px !important; font-family: 'DM Mono', monospace !important; font-size: 0.78rem !important; padding: 9px 20px !important; }
.stButton > button:hover { background: #0d3056 !important; }
hr { border-color: #ddd8ce !important; }
#MainMenu, footer, .stDeployButton { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
[data-baseweb="select"] > div { background: #ffffff !important; border-color: #ddd8ce !important; color: #1c1c2e !important; border-radius: 8px !important; }
[data-testid="stRadio"] label { color: #374151 !important; font-size: 0.85rem !important; }
</style>
"""

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#ffffff",
    font=dict(family="DM Sans", color="#374151", size=11),
    xaxis=dict(gridcolor="#f0ede6", showgrid=True, zeroline=False,
               linecolor="#ddd8ce", tickfont=dict(color="#6b7280")),
    yaxis=dict(gridcolor="#f0ede6", showgrid=True, zeroline=False,
               linecolor="#ddd8ce", tickfont=dict(color="#6b7280")),
    legend=dict(bgcolor="rgba(255,255,255,0.9)", bordercolor="#ddd8ce",
                borderwidth=1, font=dict(size=10, color="#374151")),
    margin=dict(l=52, r=16, t=40, b=40),
    title=dict(font=dict(family="DM Sans", size=13, color="#1c1c2e")),
)

AMBER_CLR = "#d97706"
RED_CLR   = "#dc2626"
OK_CLR    = "#16a34a"
PALETTE   = px.colors.qualitative.Safe


def apply_layout(fig, height: int = 300):
    fig.update_layout(**PLOTLY_LAYOUT, height=height)
    return fig


def badge(level: str) -> str:
    cls = {"OK": "badge-ok", "AMBER": "badge-amber", "RED": "badge-red"}.get(level, "badge-ok")
    return f'<span class="{cls}">{level}</span>'


def page_header(icon: str, title: str, meta: str) -> str:
    return f"""
<div class="page-header">
  <div class="page-header-icon">{icon}</div>
  <div>
    <div class="page-header-title">{title}</div>
    <div class="page-header-meta">{meta}</div>
  </div>
</div>"""
