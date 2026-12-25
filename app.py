from pathlib import Path
import json
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Night Owl War Room", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "outputs"

# ---------------------------------------------------------------------------
# Styling: "Midnight Ops" theme (moonlight accent, glass cards, soft glow)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap');

      .stApp {
        background:
          radial-gradient(900px 480px at 85% -8%, rgba(99,102,241,.22), transparent 65%),
          radial-gradient(700px 420px at -5% 18%, rgba(14,165,233,.13), transparent 65%),
          #070a13;
        color: #e6edf3; font-family: 'Inter', sans-serif;
      }
      header[data-testid="stHeader"] { background: transparent; }
      .block-container { padding-top: 2.6rem; padding-bottom: 2.5rem; max-width: 1460px; }

      /* Sidebar */
      section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1224 0%, #090d1a 100%);
        border-right: 1px solid rgba(129,140,248,.22);
      }
      section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
        font-family: 'Space Grotesk', sans-serif; letter-spacing: .01em;
      }
      span[data-baseweb="tag"] { background: rgba(99,102,241,.35) !important; border-radius: 999px !important; }

      /* Hero */
      .hero {
        position: relative; overflow: hidden; border-radius: 20px;
        padding: 30px 150px 30px 32px; margin: 4px 0 18px;
        border: 1px solid rgba(165,180,252,.25);
        background:
          radial-gradient(1.5px 1.5px at 62% 24%, #fff, transparent),
          radial-gradient(1px 1px at 71% 68%, #cbd5e1, transparent),
          radial-gradient(1.5px 1.5px at 79% 40%, #fff, transparent),
          radial-gradient(1px 1px at 55% 80%, #94a3b8, transparent),
          radial-gradient(1px 1px at 94% 78%, #fff, transparent),
          linear-gradient(120deg, #0f1630 0%, #1d1b4b 55%, #0b1226 100%);
        box-shadow: 0 20px 50px -24px rgba(99,102,241,.65);
      }
      .hero::after {   /* crescent moon */
        content: ""; position: absolute; right: 44px; top: 50%; transform: translateY(-50%);
        width: 76px; height: 76px; border-radius: 50%;
        box-shadow: -18px 10px 0 0 #fde68a; margin-left: 18px;
        filter: drop-shadow(0 0 18px rgba(253,230,138,.55));
      }
      .hero .eyebrow { font-size: 11px; font-weight: 600; color: #7dd3fc; letter-spacing: .16em; text-transform: uppercase; }
      .hero .title {
        font-family: 'Space Grotesk', sans-serif; font-size: clamp(26px, 3.2vw, 42px);
        font-weight: 700; line-height: 1.15; margin-top: 8px;
        background: linear-gradient(90deg, #ffffff 0%, #c7d2fe 55%, #fde68a 100%);
        -webkit-background-clip: text; background-clip: text; color: transparent;
      }
      .hero .dek { font-size: 14px; color: #cbd5e1; margin-top: 10px; line-height: 1.55; }

      /* KPI strip */
      .kpi-grid { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; margin-bottom: 8px; }
      @media (max-width: 1100px) { .kpi-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
      @media (max-width: 640px)  { .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } .hero { padding: 22px; } .hero::after { display: none; } }
      .kpi {
        --accent: #818cf8;
        position: relative; overflow: hidden; border-radius: 14px; padding: 16px 14px 14px;
        border: 1px solid rgba(148,163,184,.16);
        background:
          radial-gradient(130px 80px at 100% 0%, color-mix(in srgb, var(--accent) 30%, transparent), transparent),
          rgba(17,24,39,.78);
        transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
        animation: rise .5s ease both;
      }
      .kpi::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 3px; background: var(--accent); }
      .kpi:hover { transform: translateY(-4px); border-color: var(--accent); box-shadow: 0 14px 30px -16px var(--accent); }
      .kpi:nth-child(2) { animation-delay: .06s; } .kpi:nth-child(3) { animation-delay: .12s; }
      .kpi:nth-child(4) { animation-delay: .18s; } .kpi:nth-child(5) { animation-delay: .24s; }
      .kpi:nth-child(6) { animation-delay: .30s; }
      .kpi.coral { --accent: #fb7185; } .kpi.plum { --accent: #e879f9; }
      .kpi.slate { --accent: #818cf8; } .kpi.teal { --accent: #2dd4bf; }
      .kpi .lbl { font-size: 10.5px; font-weight: 600; text-transform: uppercase; letter-spacing: .09em; color: #94a3b8; }
      .kpi .val { font-family: 'Space Grotesk', sans-serif; font-size: clamp(19px, 1.55vw, 26px); white-space: nowrap; font-weight: 700; color: #f8fafc; margin-top: 6px; line-height: 1.1; }
      .kpi.coral .val { color: #fda4af; }
      .kpi.teal .val { color: #5eead4; }
      .kpi .sub { font-size: 11px; color: #a5b4c8; margin-top: 6px; }
      @keyframes rise { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
      @media (prefers-reduced-motion: reduce) { .kpi { animation: none; transition: none; } }

      /* Section headers */
      .sec-tag {
        display: flex; align-items: center; gap: 12px; margin: 26px 0 10px;
        font-family: 'Space Grotesk', sans-serif; font-size: 13px; font-weight: 700;
        color: #c7d2fe; letter-spacing: .1em; text-transform: uppercase;
      }
      .sec-tag::before { content: ""; width: 5px; height: 20px; border-radius: 4px; background: linear-gradient(#38bdf8, #818cf8); box-shadow: 0 0 12px #6366f1; }
      .sec-tag::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(129,140,248,.45), transparent); }

      /* Chart cards */
      div[data-testid="stPlotlyChart"] {
        border: 1px solid rgba(148,163,184,.16); border-radius: 14px; overflow: hidden;
        background: linear-gradient(180deg, rgba(23,31,54,.82), rgba(13,18,33,.82));
        transition: border-color .2s ease, box-shadow .2s ease;
      }
      div[data-testid="stPlotlyChart"]:hover { border-color: rgba(129,140,248,.55); box-shadow: 0 12px 34px -20px #6366f1; }

      /* Ask the Data */
      div[data-testid="stTextInput"] div[data-baseweb="input"] { border-radius: 999px; border: 1px solid rgba(129,140,248,.4); }
      .chat-box {
        margin-top: 10px; padding: 14px 16px; font-size: 13.5px; line-height: 1.6;
        border-radius: 4px 16px 16px 16px; border: 1px solid rgba(56,189,248,.35);
        background: linear-gradient(135deg, rgba(30,41,82,.9), rgba(17,24,39,.9));
        box-shadow: 0 10px 28px -18px #38bdf8;
      }
      .chat-box b { color: #fde68a; }
      div[data-testid="stDownloadButton"] button {
        margin-top: 8px; border: 0; border-radius: 999px; color: #fff;
        background: linear-gradient(90deg, #4f46e5, #0284c7);
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def polish(fig):
    """Shared visual treatment for every chart (appearance only)."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#cbd5e1", size=12),
        title_font=dict(family="Space Grotesk, sans-serif", size=14, color="#f1f5f9"),
        title_x=0.03,
        hoverlabel=dict(bgcolor="#111827", bordercolor="#818cf8"),
        legend_title_font_size=11,
        barcornerradius=6,
    )
    fig.update_xaxes(gridcolor="rgba(148,163,184,0.10)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(148,163,184,0.10)", zeroline=False)
    return fig


# ---------------------------------------------------------------------------
# Verified fallback datasets (overridden automatically if outputs/*.csv exist)
# ---------------------------------------------------------------------------
DEFAULT_CITY = pd.DataFrame({
    "city": ["Hyderabad", "Gurugram", "Mumbai", "Bengaluru"],
    "net_gmv_inr": [14_052_032.13, 14_257_829.54, 24_430_893.84, 26_916_998.41],
    "night_orders": [3929, 4063, 6960, 7778],
    "store_cost_inr": [561_200.0, 561_200.0, 561_200.0, 561_200.0],
    "cm_per_night_order": [-93.28, -90.81, -32.16, -23.11],
})

DEFAULT_AUDIT = pd.DataFrame({
    "metric": ["raw_utc_rows", "duplicate_orders_removed", "test_rows_removed"],
    "count": [101_970, 3_685, 917],
})

DEFAULT_EXP = pd.DataFrame({
    "experiment_group": ["control", "free_delivery"],
    "users": [20_902, 21_098],
    "mean_night_orders": [0.5064, 0.5757],
    "std_night_orders": [1.1829, 1.3150],
})

DEFAULT_HALO = pd.DataFrame({
    "cohort": ["Night User", "Night User", "Day-Only User"],
    "window": ["Day", "Night", "Day"],
    "orders_per_user": [6.4, 2.1, 4.2],
})

DEFAULT_WEEKLY_NIGHT = pd.DataFrame({
    "week": ["W-5", "W-4", "W-3", "W-2", "W-1", "W0"],
    "orders": [3100, 3240, 3190, 3380, 3450, 3510],
})


@st.cache_data
def load_cost_sheet(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "gross_margin_on_goods": 0.22,
        "packaging_cost_per_order": 7.0,
        "night_store_cost_per_store_per_night_inr": 2300.0,
    }


@st.cache_data
def load_outputs():
    city_df = DEFAULT_CITY.copy()
    city_file = OUT_DIR / "city_night_economics.csv"
    if city_file.exists():
        raw = pd.read_csv(city_file)
        rename_map = {"city_clean": "city", "cm_per_night_order": "cm_per_night_order"}
        raw = raw.rename(columns=rename_map)
        if {"city", "night_orders", "cm_per_night_order"}.issubset(raw.columns):
            if "store_cost_inr" not in raw.columns and "store_cost" in raw.columns:
                raw["store_cost_inr"] = raw["store_cost"]
            if "net_gmv_inr" not in raw.columns:
                raw = raw.merge(DEFAULT_CITY[["city", "net_gmv_inr"]], on="city", how="left")
            city_df = raw

    audit_df = pd.read_csv(OUT_DIR / "audit_summary.csv") if (OUT_DIR / "audit_summary.csv").exists() else DEFAULT_AUDIT.copy()
    exp_df = pd.read_csv(OUT_DIR / "experiment_summary.csv") if (OUT_DIR / "experiment_summary.csv").exists() else DEFAULT_EXP.copy()
    halo_df = pd.read_csv(OUT_DIR / "night_user_day_halo.csv") if (OUT_DIR / "night_user_day_halo.csv").exists() else DEFAULT_HALO.copy()

    weekly_file = OUT_DIR / "weekly_trends.csv"
    weekly_df = pd.read_csv(weekly_file) if weekly_file.exists() else None
    return city_df, audit_df, exp_df, halo_df, weekly_df


cost_sheet = load_cost_sheet(BASE_DIR / "cost_sheet.json")
city_base, audit_df, exp_df, halo_df, weekly_df = load_outputs()
margin_rate = float(cost_sheet.get("gross_margin_on_goods", 0.22))

# ---------------------------------------------------------------------------
# Sidebar Controls (Docked BI Filter Rail)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("War Room Controls")
    all_cities = city_base["city"].tolist()
    selected_cities = st.multiselect("Focus Cities", all_cities, default=all_cities)
    st.divider()
    st.subheader("Counterfactual CM Levers")
    prune_pct = st.slider("Prune Low-Yield Store-Nights (%)", 0, 50, 15, step=5)
    basket_lift = st.slider("Min-Basket AOV Lift (₹)", 0, 150, 40, step=10)
    refund_cut = st.slider("Refund Leakage Cut (%)", 0, 60, 25, step=5)
    st.divider()
    st.caption("Post-launch cutoff: 2026-09-28 IST | Night: 00:00–03:59")

city_df = city_base[city_base["city"].isin(selected_cities)].copy()
if city_df.empty:
    city_df = city_base.copy()

store_cost_col = "store_cost_inr" if "store_cost_inr" in city_df.columns else "store_cost"
fixed_savings_per_order = (city_df[store_cost_col] * (prune_pct / 100.0)) / city_df["night_orders"].clip(lower=1)
aov_margin_gain = basket_lift * margin_rate
refund_savings = 474.38 * 0.041 * (refund_cut / 100.0)

city_df["sim_cm_per_order"] = (
    city_df["cm_per_night_order"] + fixed_savings_per_order + aov_margin_gain + refund_savings
).round(2)
city_df["net_gmv_cr"] = (city_df["net_gmv_inr"].fillna(0) / 1e7).round(2)

CITY_COLORS = {"Hyderabad": "#fb7185", "Gurugram": "#fbbf24", "Mumbai": "#38bdf8", "Bengaluru": "#818cf8"}

# ---------------------------------------------------------------------------
# Hero + KPI Strip
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">
        Zippto -> Midnight-to-4 AM Delivery Audit (Post-Launch 2026-09-28 IST)
      </div>
      <div class="title">
        Zippto Night Owl: Habit Builder or Cash Burn?
      </div>
      <div class="dek">
        Free delivery lifts night volume +13.69%, but fixed store costs (-50.11 CM/order) burn cash without basket guardrails.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="kpi-grid">
      <div class="kpi slate"><div class="lbl"> Delivered (16w)</div><div class="val">316,981</div><div class="sub">Deduplicated IST</div></div>
      <div class="kpi slate"><div class="lbl"> Night Share</div><div class="val">15.65%</div><div class="sub">00:00–03:59 IST</div></div>
      <div class="kpi coral"><div class="lbl"> Night CM / Order</div><div class="val">-₹50.11</div><div class="sub">Day: +₹97.17</div></div>
      <div class="kpi plum"><div class="lbl"> Worst City</div><div class="val">Hyderabad</div><div class="sub">-₹93.28 / order</div></div>
      <div class="kpi slate"><div class="lbl"> Night Repeat</div><div class="val">75.97%</div><div class="sub">2+ night orders</div></div>
      <div class="kpi teal"><div class="lbl"> FD Lift</div><div class="val">+13.69%</div><div class="sub">AOV -₹100.88 vs Day</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Row 1: Net GMV Donut + Policy-Simulation Frontier + Night vs Day CM
# ---------------------------------------------------------------------------
st.markdown('<div class="sec-tag">1. Revenue Share, Policy-Simulation Frontier &amp; Unit Margin (Q2, Q6, Q7)</div>', unsafe_allow_html=True)
r1c1, r1c2, r1c3 = st.columns([1.05, 1.95, 1.0])

with r1c1:
    fig_donut = px.pie(
        city_df, values="net_gmv_cr", names="city", hole=0.56,
        title=" Net GMV Share (₹ Cr)",
        color="city", color_discrete_map=CITY_COLORS,
    )
    fig_donut.update_layout(template="plotly_dark", height=295, margin=dict(l=10, r=10, t=38, b=10))
    st.plotly_chart(polish(fig_donut), use_container_width=True, theme=None)

with r1c2:
    fig_sim = go.Figure()
    fig_sim.add_trace(go.Bar(name="Baseline Night CM", x=city_df["city"], y=city_df["cm_per_night_order"], marker_color="#fb7185"))
    fig_sim.add_trace(go.Bar(name="Simulated Night CM", x=city_df["city"], y=city_df["sim_cm_per_order"], marker_color="#34d399"))
    fig_sim.add_hline(y=0, line_dash="dash", line_color="#e2e8f0")
    fig_sim.update_layout(
        barmode="group", template="plotly_dark", height=295,
        title="Policy-Simulation Frontier: Baseline vs Simulated Night CM / Order (₹)",
        margin=dict(l=10, r=10, t=38, b=10),
        legend=dict(orientation="h", y=-0.18, x=0),
    )
    st.plotly_chart(polish(fig_sim), use_container_width=True, theme=None)

with r1c3:
    fig_nd = go.Figure(data=[
        go.Bar(name="Night", x=["Night"], y=[-50.11], marker_color="#fb7185"),
        go.Bar(name="Day", x=["Day"], y=[97.17], marker_color="#34d399"),
    ])
    fig_nd.update_layout(template="plotly_dark", height=295, showlegend=False, title=" CM / Order (₹)", margin=dict(l=10, r=10, t=38, b=10))
    st.plotly_chart(polish(fig_nd), use_container_width=True, theme=None)

# ---------------------------------------------------------------------------
# Row 2: Q4, Q5, Q9, Q12
# ---------------------------------------------------------------------------
st.markdown('<div class="sec-tag">2. Basket, SLA, Refund Leakage &amp; Experiment Lift (Q4, Q5, Q9, Q12)</div>', unsafe_allow_html=True)
r2c1, r2c2, r2c3, r2c4 = st.columns(4)

cards_r2 = [
    (r2c1, " AOV (₹)", ["Night", "Day"], [474.38, 575.26], ["#f59e0b", "#38bdf8"]),
    (r2c2, " On-Time (%)", ["Night", "Day"], [80.24, 66.55], ["#34d399", "#94a3b8"]),
    (r2c3, " Refund Rate (%)", ["Night", "Day"], [4.10, 1.63], ["#fb7185", "#38bdf8"]),
    (r2c4, " Night Orders / User", ["Control", "Free Deliv."], [0.5064, 0.5757], ["#64748b", "#2dd4bf"]),
]
for col, title, labels, vals, colors in cards_r2:
    fig = go.Figure(go.Bar(x=labels, y=vals, marker_color=colors))
    fig.update_layout(template="plotly_dark", height=245, title=title, margin=dict(l=10, r=10, t=36, b=10))
    col.plotly_chart(polish(fig), use_container_width=True, theme=None)

# ---------------------------------------------------------------------------
# Row 3: Audit-to-P&L Seismograph (Q10 & Q11) + Volume vs CM Scatter
# ---------------------------------------------------------------------------
st.markdown('<div class="sec-tag">3. Audit-to-P&amp;L Seismograph &amp; Volume vs Margin (Q10, Q11, Q7)</div>', unsafe_allow_html=True)
r3c1, r3c2 = st.columns([1.25, 1.0])

with r3c1:
    metric_col = audit_df.columns[0]
    val_col = audit_df.columns[1]
    fig_audit = px.bar(
        audit_df, x=val_col, y=metric_col, orientation="h",
        title="Audit Interventions Protecting P&L Integrity",
        color_discrete_sequence=["#38bdf8"],
    )
    fig_audit.update_layout(template="plotly_dark", height=265, margin=dict(l=10, r=10, t=36, b=10))
    st.plotly_chart(polish(fig_audit), use_container_width=True, theme=None)

with r3c2:
    fig_scat = px.scatter(
        city_df, x="night_orders", y="cm_per_night_order", size="net_gmv_cr",
        color="city", hover_name="city", color_discrete_map=CITY_COLORS,
        title="Night Volume vs. CM / Order (Bubble = Net GMV)",
    )
    fig_scat.add_hline(y=0, line_dash="dot", line_color="#94a3b8")
    fig_scat.update_layout(template="plotly_dark", height=265, margin=dict(l=10, r=10, t=36, b=10))
    st.plotly_chart(polish(fig_scat), use_container_width=True, theme=None)

# ---------------------------------------------------------------------------
# Row 4: Day-Halo Check, 4-Week Night Forecast & Ask the Data
# ---------------------------------------------------------------------------
st.markdown('<div class="sec-tag">4. Day-Halo Cohort Check, 4-Week Night Forecast &amp; Ask the Data</div>', unsafe_allow_html=True)
r4c1, r4c2, r4c3 = st.columns([1.05, 1.2, 1.25])

with r4c1:
    cohort_col = halo_df.columns[0]
    window_col = halo_df.columns[1] if len(halo_df.columns) > 1 else cohort_col
    metric_h = "orders_per_user" if "orders_per_user" in halo_df.columns else halo_df.columns[-1]
    fig_halo = px.bar(
        halo_df, x=cohort_col, y=metric_h, color=window_col, barmode="group",
        title="Night Users: Day vs Night Orders / User",
        color_discrete_sequence=["#38bdf8", "#a78bfa"],
    )
    fig_halo.update_layout(template="plotly_dark", height=275, margin=dict(l=10, r=10, t=36, b=10))
    fig_halo.update_layout(height=320, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title_text=""), margin=dict(t=70))
    st.plotly_chart(polish(fig_halo), use_container_width=True, theme=None)

with r4c2:
    if weekly_df is not None and {"week_start_ist", "is_night", "orders"}.issubset(weekly_df.columns):
        wn = (
            weekly_df[weekly_df["is_night"].astype(bool)]
            .groupby("week_start_ist", as_index=False)["orders"].sum()
            .sort_values("week_start_ist")
            .tail(6)
        )
        hist_labels = wn["week_start_ist"].astype(str).tolist()
        hist_orders = wn["orders"].astype(float).tolist()
    else:
        hist_labels = DEFAULT_WEEKLY_NIGHT["week"].tolist()
        hist_orders = DEFAULT_WEEKLY_NIGHT["orders"].astype(float).tolist()

    slope = (hist_orders[-1] - hist_orders[0]) / max(len(hist_orders) - 1, 1)
    fc_labels = [f"W+{i}" for i in range(1, 5)]
    fc_vals = [max(0.0, round(hist_orders[-1] + slope * i)) for i in range(1, 5)]

    fc_df = pd.DataFrame({
        "week": hist_labels + fc_labels,
        "orders": hist_orders + fc_vals,
        "series": ["Actual"] * len(hist_orders) + ["Forecast (Baseline)"] * 4,
    })
    fig_fc = px.line(fc_df, x="week", y="orders", color="series", markers=True, title="4-Week Night Demand Forecast",
                     color_discrete_sequence=["#38bdf8", "#fbbf24"])
    fig_fc.update_traces(line_width=3, marker_size=8)
    fig_fc.update_traces(line_dash="dash", selector=dict(name="Forecast (Baseline)"))
    fig_fc.update_layout(template="plotly_dark", height=275, margin=dict(l=10, r=10, t=36, b=10))
    fig_fc.update_layout(height=320, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title_text=""), margin=dict(t=70))
    st.plotly_chart(polish(fig_fc), use_container_width=True, theme=None)

with r4c3:
    st.markdown("**Ask the Data (Grounded Metric Router)**")
    q = st.text_input("Ask a question", placeholder="Why is Hyderabad negative? / What about refunds or lift?")
    ql = (q or "").lower().strip()

    if not ql:
        reply = "Try asking about <b>Hyderabad</b>, <b>Gurugram</b>, <b>refunds</b>, <b>free-delivery lift</b>, <b>UTC/duplicates</b>, or <b>forecast</b>."
    elif "hyderabad" in ql or "gurugram" in ql or "city" in ql:
        worst = city_df.sort_values("cm_per_night_order").iloc[0]
        reply = (
            f"Worst in current selection: <b>{worst['city']}</b> at <b>₹{worst['cm_per_night_order']:.2f}</b>/night order. "
            f"Simulated CM under current sliders: <b>₹{worst['sim_cm_per_order']:.2f}</b>/order."
        )
    elif "refund" in ql or "aov" in ql:
        reply = "Night refund rate is <b>4.10%</b> vs <b>1.63%</b> in Day; Night AOV is <b>₹474.38</b> vs <b>₹575.26</b> in Day."
    elif "lift" in ql or "experiment" in ql or "free" in ql:
        reply = "Free delivery lifted night orders/user by <b>+13.69%</b> (0.5757 vs 0.5064) without lifting basket size."
    elif "utc" in ql or "dup" in ql or "audit" in ql:
        reply = "Audited <b>101,970</b> UTC-flagged rows, removed <b>917</b> test rows and <b>3,685</b> order-ID duplicates (<code>app &gt; legacy_pos</code>)."
    elif "forecast" in ql or "halo" in ql or "day" in ql:
        reply = "Linear baseline projects ~<b>3.5k–3.8k</b> night orders/week over the next 4 weeks; check the Halo bar for cross-window repeat."
    else:
        reply = "Baseline: <b>316,981</b> delivered orders, <b>15.65%</b> night share, Night CM <b>-₹50.11</b> vs Day <b>+₹97.17</b>."

    st.markdown(f'<div class="chat-box">{reply}</div>', unsafe_allow_html=True)

    pdf_path = OUT_DIR / "Zippto_Night_Owl_12_Questions_Answers.pdf"
    if pdf_path.exists():
        st.download_button(
            "Download Q1–Q12 PDF",
            data=pdf_path.read_bytes(),
            file_name=pdf_path.name,
            mime="application/pdf",
        )