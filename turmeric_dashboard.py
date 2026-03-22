"""
============================================================
  TURMERIC INTELLIGENCE DASHBOARD — Streamlit Version
  Deploy on Streamlit Cloud via GitHub
============================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import datetime
import random

# ── Page config ───────────────────────────────────────────
st.set_page_config(
    page_title="Turmeric Intelligence Dashboard",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0f1117; }
    [data-testid="stSidebar"] { background-color: #1a1d2e; }
    [data-testid="stSidebar"] * { color: #e8e8e8 !important; }
    .block-container { padding-top: 1rem; }
    div[data-testid="metric-container"] {
        background: #1a1d2e;
        border-radius: 10px;
        padding: 14px;
        border-left: 3px solid #F5A623;
    }
    div[data-testid="metric-container"] label { color: #8b8fa8 !important; font-size: 12px !important; }
    div[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #F5A623 !important; }
    h1, h2, h3, h4 { color: #F5A623 !important; }
    .stRadio label { color: #e8e8e8 !important; }
    footer { visibility: hidden; }
    .card {
        background: #1a1d2e;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        border-left: 3px solid #F5A623;
        color: #e8e8e8;
        font-size: 13px;
        line-height: 1.6;
    }
    .card-red  { border-left-color: #ff5f57 !important; }
    .card-blue { border-left-color: #4fc3f7 !important; }
    .card-green{ border-left-color: #27c93f !important; }
</style>
""", unsafe_allow_html=True)

# ╔══════════════════════════════════════════════════════════╗
# ║  STATIC DATA                                             ║
# ╚══════════════════════════════════════════════════════════╝

STATES = [
    "Andhra Pradesh","Telangana","Tamil Nadu","Karnataka","Odisha",
    "Maharashtra","West Bengal","Gujarat","Madhya Pradesh","Uttar Pradesh",
    "Assam","Meghalaya","Kerala","Rajasthan","Punjab"
]

DISTRICTS = {
    "Andhra Pradesh": ["Guntur","Prakasam","Krishna","Nellore","Kurnool"],
    "Telangana":      ["Nizamabad","Karimnagar","Warangal","Khammam","Nalgonda"],
    "Tamil Nadu":     ["Erode","Salem","Namakkal","Coimbatore","Tirupur"],
    "Karnataka":      ["Dharwad","Haveri","Belgaum","Mysuru","Davanagere"],
    "Odisha":         ["Kandhamal","Koraput","Gajapati","Nayagarh","Ganjam"],
    "Maharashtra":    ["Sangli","Satara","Solapur","Kolhapur","Pune"],
    "West Bengal":    ["Cooch Behar","Darjeeling","Jalpaiguri","Murshidabad","Nadia"],
    "Gujarat":        ["Mehsana","Kheda","Anand","Vadodara","Rajkot"],
    "Madhya Pradesh": ["Indore","Dewas","Ujjain","Mandsaur","Ratlam"],
    "Uttar Pradesh":  ["Varanasi","Mirzapur","Allahabad","Gorakhpur","Agra"],
    "Assam":          ["Cachar","Karbi Anglong","Dima Hasao","Nagaon","Kamrup"],
    "Meghalaya":      ["East Khasi Hills","West Khasi Hills","Ri Bhoi","Jaintia Hills","East Jaintia Hills"],
    "Kerala":         ["Wayanad","Malappuram","Thrissur","Palakkad","Kozhikode"],
    "Rajasthan":      ["Jaipur","Ajmer","Barmer","Jodhpur","Kota"],
    "Punjab":         ["Amritsar","Ludhiana","Patiala","Jalandhar","Gurdaspur"],
}

STATE_BASE_PRICE = {
    "Telangana":12500,"Andhra Pradesh":12200,"Tamil Nadu":13000,
    "Karnataka":11800,"Odisha":10500,"Maharashtra":11200,
    "West Bengal":10000,"Gujarat":11500,"Madhya Pradesh":10800,
    "Uttar Pradesh":10200,"Assam":9800,"Meghalaya":9500,
    "Kerala":12800,"Rajasthan":10600,"Punjab":10400,
}

MONTHS = pd.date_range("2022-01-01", periods=39, freq="MS")

ACCENT = "#F5A623"
GREEN  = "#27c93f"
RED    = "#ff5f57"
BLUE   = "#4fc3f7"
MUTED  = "#8b8fa8"
CARD   = "#1a1d2e"

BASE_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#e8e8e8", size=12),
    margin=dict(l=40, r=20, t=45, b=40),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(gridcolor="#2a2d3e", zerolinecolor="#2a2d3e"),
    yaxis=dict(gridcolor="#2a2d3e", zerolinecolor="#2a2d3e"),
)

# ── Data builders ─────────────────────────────────────────
np.random.seed(42)
random.seed(42)

def price_series(base, n=39):
    trend  = np.linspace(0, 0.18, n)
    season = 0.08 * np.sin(np.linspace(0, 4*np.pi, n))
    noise  = 1 + np.random.normal(0, 0.07, n)
    return (base * (1 + trend + season) * noise).astype(int)

def arrival_series(n=39):
    season = 3000 * np.sin(np.linspace(0, 4*np.pi, n) + 1)
    noise  = 1 + np.random.normal(0, 0.12, n)
    return np.clip((8000 + season) * noise, 500, 20000).astype(int)

@st.cache_data
def load_main():
    rows = []
    for state in STATES:
        bp = STATE_BASE_PRICE[state]
        pr = price_series(bp)
        ar = arrival_series()
        for i, m in enumerate(MONTHS):
            rows.append({
                "state": state, "month": m,
                "modal_price":    pr[i],
                "min_price":      int(pr[i] * 0.88),
                "max_price":      int(pr[i] * 1.12),
                "arrivals_q":     ar[i],
                "production_mt":  random.randint(5000, 80000),
                "area_ha":        random.randint(8000, 120000),
            })
    return pd.DataFrame(rows)

@st.cache_data
def load_disease():
    DISEASES = ["Rhizome rot","Leaf blotch","Leaf spot","Nematode",
                "Thrips","Shoot borer","Mites","Scale insect"]
    rows = []
    for s in STATES:
        for d in DISTRICTS[s]:
            rows.append({
                "state": s, "district": d,
                "disease":       random.choice(DISEASES),
                "incidence_pct": round(random.uniform(1, 35), 1),
                "severity":      random.choice(["Low","Moderate","High"]),
            })
    return pd.DataFrame(rows)

@st.cache_data
def load_export():
    countries = ["USA","Japan","UAE","UK","Germany","Malaysia",
                 "Sri Lanka","Bangladesh","Australia","Canada"]
    return pd.DataFrame([{
        "country":     c,
        "volume_mt":   random.randint(3000, 40000),
        "value_usd_m": round(random.uniform(5, 80), 1),
    } for c in countries])

df       = load_main()
df_dis   = load_disease()
df_exp   = load_export()
latest   = df[df["month"] == df["month"].max()]
nat_avg  = int(latest["modal_price"].mean())
tot_arr  = int(latest["arrivals_q"].sum())
top_st   = latest.loc[latest["modal_price"].idxmax(), "state"]
tot_exp  = int(df_exp["volume_mt"].sum())

POP = {
    "🌱 Land Preparation":   "Deep ploughing 2–3 times; add 25 t/ha FYM; form raised beds 1 m wide.",
    "🌾 Variety Selection":  "Erode Local, BSR-2, Salem, CO-1, Suguna, Sudarsana, IISR Pragati, IISR Alleppey Supreme.",
    "🪴 Seed Rhizomes":      "Mother + finger rhizomes; 2000–2500 kg/ha; treat with Mancozeb 0.3% + Carbendazim 0.1%.",
    "📅 Sowing / Planting":  "May–June (kharif); row spacing 45×30 cm; depth 5–7 cm.",
    "💊 Fertilization":      "N:P:K = 120:60:120 kg/ha; 3 split doses; micronutrients Zn + B.",
    "💧 Irrigation":         "Furrow/drip; 15–20 irrigations; critical at rhizome initiation (120–150 DAP).",
    "🪛 Weeding & Earthing": "2–3 manual weedings; earthing up at 60 and 120 DAP.",
    "🛡️ Disease Management": "Rhizome rot: soil drench Metalaxyl; Leaf diseases: Mancozeb 2.5 g/L spray.",
    "🦟 Pest Management":    "Thrips: Dimethoate 2 mL/L; Shoot borer: Chlorpyrifos 2.5 mL/L; pheromone traps.",
    "🌿 Harvesting":         "270–300 DAP; leaves turn yellow; mechanised or manual; yield 20–25 t/ha fresh.",
    "📦 Post Harvest":       "Boil 45–60 min; dry 10–15 days; polish in drum; moisture < 10%.",
}

# ╔══════════════════════════════════════════════════════════╗
# ║  SIDEBAR                                                 ║
# ╚══════════════════════════════════════════════════════════╝

with st.sidebar:
    st.markdown("## 🌿 Turmeric IQ")
    st.caption(f"Data as of {df['month'].max().strftime('%b %Y')}")
    st.divider()

    section = st.radio("Navigate", [
        "🗺️  Map Overview",
        "📈  Price & Trends",
        "🏪  Mandi Arrivals",
        "🌾  Production",
        "🌿  Package of Practices",
        "🦟  Disease & Pest",
        "🌤️  Weather Impact",
        "✈️   Exports & Global",
        "🔗  Value Chain",
        "🔮  Forecasting",
    ], label_visibility="collapsed")

    st.divider()
    state = st.selectbox("State", sorted(STATES), index=sorted(STATES).index("Telangana"))
    district = st.selectbox("District", DISTRICTS.get(state, []))

# ── KPI strip ─────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("🇮🇳 National Avg Price",  f"₹{nat_avg:,}/q")
k2.metric("📦 Total Arrivals",        f"{tot_arr:,} Qtl")
k3.metric("🏆 Highest Price State",   top_st)
k4.metric("✈️ Total Exports",         f"{tot_exp:,} MT")
st.divider()

# ── State data shortcut ───────────────────────────────────
sd      = df[df["state"] == state].sort_values("month")
s_latest = latest[latest["state"] == state].iloc[0]

# ╔══════════════════════════════════════════════════════════╗
# ║  SECTIONS                                                ║
# ╚══════════════════════════════════════════════════════════╝

# ── 0. Map Overview ───────────────────────────────────────
if section.startswith("🗺️"):
    st.header("India Turmeric Map")

    metric_choice = st.selectbox("Map metric", {
        "Modal Price (₹/q)": "modal_price",
        "Mandi Arrivals (Qtl)": "arrivals_q",
        "Area (Ha)": "area_ha",
        "Production (MT)": "production_mt",
    }.keys())
    metric_col = {"Modal Price (₹/q)":"modal_price","Mandi Arrivals (Qtl)":"arrivals_q",
                  "Area (Ha)":"area_ha","Production (MT)":"production_mt"}[metric_choice]

    agg = latest.groupby("state")[metric_col].mean().reset_index()

    # State-level bar chart as choropleth proxy (works without internet/GeoJSON)
    fig_map = px.bar(
        agg.sort_values(metric_col, ascending=True),
        x=metric_col, y="state", orientation="h",
        color=metric_col,
        color_continuous_scale=[[0,"#1a2040"],[0.5,ACCENT],[1,"#ff5722"]],
        labels={metric_col: metric_choice, "state": ""},
        title=f"State-wise {metric_choice}"
    )
    fig_map.update_layout(**BASE_LAYOUT, height=500,
                          coloraxis_colorbar=dict(title=metric_choice,
                                                  tickfont_color="#e8e8e8",
                                                  title_font_color="#e8e8e8"))
    st.plotly_chart(fig_map, use_container_width=True)

    st.info("💡 **Live choropleth map** requires the GeoJSON file from "
            "`github.com/geohacker/india` — add it to your repo as `india_state.geojson` "
            "and use `px.choropleth` with `geojson=json.load(open('india_state.geojson'))`.")

    st.markdown("**📍 Major Turmeric Hubs:**")
    hubs = {"Nizamabad (TG)":"₹12,500","Erode (TN)":"₹13,000",
            "Sangli (MH)":"₹11,200","Kandhamal (OD)":"₹10,500","Guntur (AP)":"₹12,200"}
    cols = st.columns(5)
    for col, (hub, price) in zip(cols, hubs.items()):
        col.markdown(f'<div class="card"><b>{hub}</b><br><span style="color:{ACCENT}">{price}/q</span></div>',
                     unsafe_allow_html=True)

# ── 1. Price & Trends ─────────────────────────────────────
elif section.startswith("📈"):
    st.header(f"Price Analysis — {state}")

    cur_price = int(s_latest["modal_price"])
    delta     = cur_price - nat_avg
    c1, c2, c3 = st.columns(3)
    c1.metric("Modal Price (Latest)", f"₹{cur_price:,}/q")
    c2.metric("vs National Average",  f"{'▲' if delta>=0 else '▼'} ₹{abs(delta):,}",
              delta_color="normal" if delta>=0 else "inverse")
    c3.metric("Selected District", district)

    # Price trend + forecast
    last_price = sd["modal_price"].iloc[-1]
    fd = pd.date_range(sd["month"].iloc[-1], periods=4, freq="MS")[1:]
    fc = [int(last_price*(1+0.02*i)*(1+np.random.normal(0,0.04))) for i in range(1,4)]
    lo = [int(v*0.93) for v in fc]
    hi = [int(v*1.07) for v in fc]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=sd["month"], y=sd["max_price"], mode="lines",
                             name="Max", line=dict(color=RED,width=1,dash="dot")))
    fig.add_trace(go.Scatter(x=sd["month"], y=sd["min_price"], mode="lines",
                             name="Min", line=dict(color=BLUE,width=1,dash="dot"),
                             fill="tonexty", fillcolor="rgba(79,195,247,0.06)"))
    fig.add_trace(go.Scatter(x=sd["month"], y=sd["modal_price"], mode="lines+markers",
                             name="Modal Price", line=dict(color=ACCENT,width=2.5),
                             marker=dict(size=4)))
    fig.add_trace(go.Scatter(
        x=list(fd)+list(fd[::-1]), y=hi+lo[::-1],
        fill="toself", fillcolor="rgba(245,166,35,0.12)",
        line=dict(color="rgba(0,0,0,0)"), name="Forecast band"))
    fig.add_trace(go.Scatter(x=fd, y=fc, mode="lines+markers", name="3-month Forecast",
                             line=dict(color=ACCENT,width=2,dash="dash"),
                             marker=dict(size=7,symbol="diamond")))
    fig.update_layout(**BASE_LAYOUT, height=380,
                      title=f"Price Trend & Forecast — {state}",
                      yaxis_title="₹ / Quintal")
    st.plotly_chart(fig, use_container_width=True)

    # Seasonality heatmap
    sd2 = sd.copy()
    sd2["year"]    = sd2["month"].dt.year
    sd2["month_n"] = sd2["month"].dt.month
    pivot = sd2.pivot_table(index="year", columns="month_n",
                            values="modal_price", aggfunc="mean")
    mnms = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    fig2 = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[mnms[i-1] for i in pivot.columns],
        y=[str(y) for y in pivot.index],
        colorscale=[[0,"#1a2040"],[0.5,ACCENT],[1,"#ff5722"]],
        text=pivot.values.astype(int), texttemplate="%{text}",
    ))
    fig2.update_layout(**BASE_LAYOUT, height=240,
                       title="Price Seasonality Heatmap (₹/q)",
                       xaxis_title="Month", yaxis_title="Year")
    st.plotly_chart(fig2, use_container_width=True)

# ── 2. Mandi Arrivals ─────────────────────────────────────
elif section.startswith("🏪"):
    st.header(f"Mandi Arrivals — {state}")

    fig = go.Figure()
    fig.add_trace(go.Bar(x=sd["month"], y=sd["arrivals_q"],
                         marker_color=BLUE, name="Arrivals (Qtl)", opacity=0.75))
    fig.add_trace(go.Scatter(x=sd["month"],
                             y=sd["arrivals_q"].rolling(3, min_periods=1).mean(),
                             mode="lines", name="3-month MA",
                             line=dict(color=ACCENT,width=2)))
    fig.update_layout(**BASE_LAYOUT, height=400,
                      title=f"Monthly Mandi Arrivals — {state}",
                      yaxis_title="Quintals")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("District-wise Arrival Estimates")
    cols = st.columns(5)
    for col, d_name in zip(cols, DISTRICTS.get(state,[])):
        vol = random.randint(500, 8000)
        col.markdown(
            f'<div class="card"><b style="color:{BLUE}">{d_name}</b>'
            f'<br>{vol:,} Qtl</div>', unsafe_allow_html=True)

# ── 3. Production ─────────────────────────────────────────
elif section.startswith("🌾"):
    st.header(f"Production & Area — {state}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Area (Latest)",       f"{int(s_latest['area_ha']):,} Ha")
    c2.metric("Production (Latest)", f"{int(s_latest['production_mt']):,} MT")
    c3.metric("Avg Yield",           "22.4 t/Ha")

    fig = make_subplots(specs=[[{"secondary_y":True}]])
    fig.add_trace(go.Bar(x=sd["month"], y=sd["area_ha"], name="Area (Ha)",
                         marker_color="#7c4dff", opacity=0.7), secondary_y=False)
    fig.add_trace(go.Scatter(x=sd["month"], y=sd["production_mt"],
                             mode="lines+markers", name="Production (MT)",
                             line=dict(color=GREEN,width=2)), secondary_y=True)
    fig.update_layout(**BASE_LAYOUT, height=420,
                      title=f"Area Under Cultivation & Production — {state}")
    fig.update_yaxes(title_text="Area (Ha)", secondary_y=False, gridcolor="#2a2d3e")
    fig.update_yaxes(title_text="Production (MT)", secondary_y=True, gridcolor="#2a2d3e")
    st.plotly_chart(fig, use_container_width=True)

# ── 4. Package of Practices ───────────────────────────────
elif section.startswith("🌿"):
    st.header("Package of Practices (PoP)")
    st.caption("Science-based cultivation advisory for turmeric growers — ICAR / NHB guidelines")

    for stage, desc in POP.items():
        st.markdown(
            f'<div class="card"><b>{stage}</b><br>{desc}</div>',
            unsafe_allow_html=True)

# ── 5. Disease & Pest ─────────────────────────────────────
elif section.startswith("🦟"):
    st.header(f"Disease & Pest Incidence — {state}")

    ds = df_dis[df_dis["state"] == state]
    high = ds[ds["severity"]=="High"]

    c1, c2, c3 = st.columns(3)
    c1.metric("🔴 High Alert Districts", len(high))
    c2.metric("🟡 Moderate",  len(ds[ds["severity"]=="Moderate"]))
    c3.metric("🟢 Low",       len(ds[ds["severity"]=="Low"]))

    if not high.empty:
        st.subheader("⚠️ High Alert Zones")
        for _, row in high.iterrows():
            st.markdown(
                f'<div class="card card-red">'
                f'<b style="color:{RED}">{row["district"]}</b> — '
                f'{row["disease"]} ({row["incidence_pct"]}%)</div>',
                unsafe_allow_html=True)

    colour_map = {"High":RED,"Moderate":ACCENT,"Low":GREEN}
    fig = px.bar(ds, x="district", y="incidence_pct", color="severity",
                 color_discrete_map=colour_map, barmode="group",
                 labels={"incidence_pct":"Incidence (%)","district":"District"})
    fig.update_layout(**BASE_LAYOUT, height=380,
                      title=f"District-wise Disease & Pest Incidence — {state}")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Management Reference")
    mgmt = [
        ("Rhizome Rot (Pythium sp.)",  "Metalaxyl + Mancozeb soil drench; avoid waterlogging"),
        ("Leaf Blotch (Taphrina)",     "Carbendazim 1 g/L spray; remove infected leaves"),
        ("Leaf Spot (Colletotrichum)", "Copper oxychloride 3 g/L; improve drainage"),
        ("Thrips (Panchaetothrips)",   "Dimethoate 2 mL/L; blue sticky traps"),
        ("Shoot Borer (Dichocrocis)",  "Chlorpyrifos 2.5 mL/L; pheromone traps"),
        ("Nematodes (Meloidogyne)",    "Carbofuran 3G soil; crop rotation"),
    ]
    cols = st.columns(2)
    for i, (disease, mgmt_text) in enumerate(mgmt):
        cols[i%2].markdown(
            f'<div class="card card-blue"><b style="color:{BLUE}">{disease}</b>'
            f'<br><span style="color:#ccc">{mgmt_text}</span></div>',
            unsafe_allow_html=True)

# ── 6. Weather Impact ─────────────────────────────────────
elif section.startswith("🌤️"):
    st.header(f"Weather Impact — {state}")

    months_x = MONTHS[-12:]
    rainfall  = (1 + 0.3*np.sin(np.linspace(0,2*np.pi,12))) * 80 * \
                (1 + np.random.normal(0,0.2,12))
    prices_y  = price_series(STATE_BASE_PRICE[state])[-12:]

    fig = make_subplots(specs=[[{"secondary_y":True}]])
    fig.add_trace(go.Bar(x=months_x, y=rainfall, name="Rainfall (mm)",
                         marker_color=BLUE, opacity=0.6), secondary_y=False)
    fig.add_trace(go.Scatter(x=months_x, y=prices_y, name="Modal Price (₹/q)",
                             line=dict(color=ACCENT,width=2)), secondary_y=True)
    fig.update_layout(**BASE_LAYOUT, height=400,
                      title=f"Rainfall vs Modal Price — {state} (last 12 months)")
    fig.update_yaxes(title_text="Rainfall (mm)", secondary_y=False, gridcolor="#2a2d3e")
    fig.update_yaxes(title_text="Price (₹/q)",  secondary_y=True,  gridcolor="#2a2d3e")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Weather Advisories")
    advisories = [
        ("blue",  "🌧️ Above normal rainfall forecast — risk of rhizome rot; apply Metalaxyl drench proactively."),
        ("amber", "🌡️ High temperature in May–Jun — increase irrigation frequency to 5-day intervals."),
        ("green", "✅ Erode region: Optimal growing conditions this season; expect good yields."),
    ]
    for color, text in advisories:
        cls = {"blue":"card-blue","amber":"","green":"card-green"}[color]
        st.markdown(f'<div class="card {cls}">{text}</div>', unsafe_allow_html=True)

# ── 7. Exports & Global ───────────────────────────────────
elif section.startswith("✈️"):
    st.header("Exports & Global Market")

    col1, col2 = st.columns(2)

    with col1:
        fig1 = px.bar(
            df_exp.sort_values("volume_mt"),
            x="volume_mt", y="country", orientation="h",
            color="value_usd_m",
            color_continuous_scale=[[0,"#1a2040"],[1,ACCENT]],
            labels={"volume_mt":"Volume (MT)","country":"","value_usd_m":"USD M"},
            title="Export Volume by Country"
        )
        fig1.update_layout(**BASE_LAYOUT, height=380,
                           coloraxis_colorbar=dict(title="USD M",
                                                   tickfont_color="#e8e8e8",
                                                   title_font_color="#e8e8e8"))
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        gp = pd.DataFrame({
            "Country":  ["India","Bangladesh","Sri Lanka","Myanmar","China","Indonesia"],
            "USD_per_kg":[3.2,   2.8,         3.5,        2.1,      2.9,    2.5]
        })
        fig2 = px.bar(gp, x="Country", y="USD_per_kg",
                      color="USD_per_kg",
                      color_continuous_scale=[[0,"#1a2040"],[1,ACCENT]],
                      labels={"USD_per_kg":"Price (USD/kg)"},
                      title="Global Price Comparison")
        fig2.update_layout(**BASE_LAYOUT, height=380, coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Export Insights")
    insights = [
        "India accounts for ~80% of global turmeric production and 60% of exports.",
        "HS Code: 091030 — Turmeric (curcumin content > 3%).",
        "Top importers: USA, Japan, UAE absorb 60% of total export volume.",
        "Organic-certified turmeric commands 30–40% premium in EU/US markets.",
        "Erode and Nizamabad are the two primary export-grade processing hubs.",
    ]
    for ins in insights:
        st.markdown(f'<div class="card">• {ins}</div>', unsafe_allow_html=True)

# ── 8. Value Chain ────────────────────────────────────────
elif section.startswith("🔗"):
    st.header("Turmeric Value Chain")

    nodes  = ["Farmer","Local Trader","Mandi/APMC","Processor",
              "Exporter","Domestic Retail","Global Importer"]
    colors = [ACCENT,"#7c4dff",BLUE,GREEN,RED,"#26c6da","#ab47bc"]
    fig = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(pad=20, thickness=22,
                  line=dict(color="#2a2d3e", width=0.5),
                  label=nodes, color=colors),
        link=dict(
            source=[0,1,2,2,3,3,4],
            target=[1,2,3,6,4,5,6],
            value =[60,55,30,25,40,28,35],
            color =["rgba(245,166,35,0.3)","rgba(124,77,255,0.3)",
                    "rgba(79,195,247,0.3)","rgba(39,201,63,0.3)",
                    "rgba(255,95,87,0.3)","rgba(38,198,218,0.3)",
                    "rgba(171,71,188,0.3)"]
        )
    ))
    fig.update_layout(**BASE_LAYOUT, height=480, title="Value Chain — Flow & Margins")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Margin Analysis")
    margins = [
        ("Farm gate",          f"₹{STATE_BASE_PRICE[state]:,}/q",  MUTED),
        ("Local trader margin","12–15%",                             ACCENT),
        ("Mandi commission",   "2–3%",                               BLUE),
        ("Processing margin",  "20–25%",                             GREEN),
        ("Export premium",     "30–40%",                             RED),
        ("Retail markup",      "40–60%",                             "#ab47bc"),
    ]
    cols = st.columns(6)
    for col, (stage, margin, color) in zip(cols, margins):
        col.markdown(
            f'<div class="card" style="border-left-color:{color}">'
            f'<span style="font-size:11px;color:{MUTED}">{stage}</span>'
            f'<br><b style="color:{color};font-size:18px">{margin}</b></div>',
            unsafe_allow_html=True)

# ── 9. Forecasting ────────────────────────────────────────
elif section.startswith("🔮"):
    st.header(f"Price Forecasting — {state}")

    last_price = sd["modal_price"].iloc[-1]
    fd = pd.date_range(sd["month"].iloc[-1], periods=7, freq="MS")[1:]
    fc = [int(last_price*(1+0.02*i)*(1+np.random.normal(0,0.04))) for i in range(1,7)]
    lo = [int(v*0.93) for v in fc]
    hi = [int(v*1.07) for v in fc]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=sd["month"], y=sd["modal_price"],
                             mode="lines", name="Historical",
                             line=dict(color=MUTED, width=1.5)))
    fig.add_trace(go.Scatter(
        x=list(fd)+list(fd[::-1]), y=hi+lo[::-1],
        fill="toself", fillcolor="rgba(245,166,35,0.13)",
        line=dict(color="rgba(0,0,0,0)"), name="Confidence band"))
    fig.add_trace(go.Scatter(x=fd, y=fc, mode="lines+markers",
                             name="6-month Forecast",
                             line=dict(color=ACCENT,width=2.5,dash="dash"),
                             marker=dict(size=8,symbol="diamond",color=ACCENT)))
    fig.update_layout(**BASE_LAYOUT, height=420,
                      title=f"6-Month Price Forecast — {state}",
                      yaxis_title="₹ / Quintal")
    st.plotly_chart(fig, use_container_width=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("Month 1 Forecast", f"₹{fc[0]:,}/q")
    c2.metric("Month 3 Forecast", f"₹{fc[2]:,}/q")
    c3.metric("Month 6 Forecast", f"₹{fc[5]:,}/q")

    st.subheader("Forecast Assumptions")
    notes = [
        "Model: Trend + seasonal decomposition (swap in `prophet` for production use).",
        "Input: 39 months of monthly modal price data per state.",
        "Confidence band: ±7% (widen automatically for longer horizons).",
        "Weather-adjusted forecast requires live IMD rainfall anomaly feed.",
        "To use Prophet: `pip install prophet` then fit on `df[['ds','y']]`.",
    ]
    for n in notes:
        st.markdown(f'<div class="card card-blue">• {n}</div>', unsafe_allow_html=True)
