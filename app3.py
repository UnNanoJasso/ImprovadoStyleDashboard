"""
IMPROVADO-INSPIRED MARKETING INSIGHTS DASHBOARD
================================================

Purpose
-------
A Streamlit demonstration dashboard recreating the broad layout of the
provided Improvado Marketing Insights screenshot.

Data
----
All records are synthetic and generated locally by make_data(). No real
advertising accounts, APIs, credentials, or databases are accessed.

Run
---
    pip install -r requirements.txt
    streamlit run app.py

Main sections
-------------
1. Page configuration and custom CSS theme.
2. Deterministic synthetic marketing-data generation.
3. Sidebar navigation and top-level filters.
4. Filtered KPI calculations and sparklines.
5. Monthly channel-spend chart and three performance tables.

Important implementation notes
-------------------------------
* The sidebar currently changes its selected item but does not yet switch
  between distinct page layouts.
* KPI delta labels and table percentage-change columns are illustrative
  placeholders; they are not calculated from historical comparison data.
* The generated trend_weight field is reserved for future chart experiments.
"""

# Streamlit provides the web application framework and interactive UI widgets.
import streamlit as st
# Pandas handles the tabular synthetic dataset, filtering, grouping, and aggregation.
import pandas as pd
# NumPy supplies reproducible random-number generation and numerical calculations.
import numpy as np
# Plotly builds the interactive multi-series time-series chart.
import plotly.graph_objects as go
# date is used to define the initial date range in the Streamlit date picker.
from datetime import date

# Configure the browser tab and overall Streamlit page layout.
# This must be called before other Streamlit UI commands.
st.set_page_config(
    page_title="Improvado | Marketing Insights",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# THEME AND CUSTOM CSS
# ---------------------------------------------------------------------------
# Streamlit widgets are rendered by Streamlit's frontend. The CSS below adjusts
# the visual presentation to resemble the supplied Improvado dashboard:
#   * dark-purple navigation/sidebar,
#   * pale-gray application canvas,
#   * white rounded cards,
#   * purple accents and compact typography.
#
# The CSS targets some Streamlit data-testid attributes. Those selectors are
# useful for styling, but may need minor updates after major Streamlit releases.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #f5f6fa; color: #28243f; }
[data-testid="stSidebar"] { background: #2d245c; }
[data-testid="stSidebar"] * { color: #f4f0ff !important; }
[data-testid="stSidebar"] .stRadio label { padding: 7px 8px; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #c7c0df; }
.block-container { padding-top: 1rem; padding-bottom: 1.5rem; max-width: 1800px; }
.topbar {
    background: #2d245c; padding: 10px 14px; border-radius: 12px;
    color: white; margin-bottom: 14px;
}
.brand { font-size: 22px; font-weight: 700; letter-spacing: -.7px; }
.brand-dot { display:inline-block; background:#d92bc5; border-radius:50%; padding:5px 9px; margin-right:7px; }
.panel {
    background: white; border: 1px solid #e7e7ee; border-radius: 14px;
    padding: 15px 16px; box-shadow: 0 2px 5px rgba(25,20,50,.10);
    margin-bottom: 14px;
}
.panel-title { font-size: 16px; font-weight: 600; margin: 0 0 10px 0; color:#343044; }
.kpi {
    background:white; border:1px solid #e8e8ef; border-radius:13px;
    padding: 15px 12px 10px; min-height: 145px;
    box-shadow:0 2px 5px rgba(25,20,50,.10); text-align:center;
}
.kpi-label { color:#777482; font-size:13px; margin-bottom:4px; }
.kpi-value { color:#17151d; font-size:27px; font-weight:500; line-height:1.2; }
.kpi-delta { font-size:12px; margin:4px 0 2px; }
.up { color:#5a9c62; } .down { color:#e45a58; }
.spark { height:34px; width:100%; }
.small-muted { color:#8b8995; font-size:11px; }
div[data-testid="stSelectbox"] > label, div[data-testid="stDateInput"] > label { color:#ddd7f3; }
div[data-testid="stSelectbox"] [data-baseweb="select"] { background:#40366f; border-radius:20px; }
div[data-testid="stSelectbox"] [data-baseweb="select"] * { color:white; }
div[data-testid="stDateInput"] input { background:#40366f; color:white; }
[data-testid="stDataFrame"] { border-radius:8px; }
hr { border-color:#e8e7ee; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SYNTHETIC DATA GENERATION
# ---------------------------------------------------------------------------
# No external API, database, credentials, or marketing account is required.
# This function creates plausible demo records for the dashboard to display.
#
# @st.cache_data tells Streamlit to cache the returned DataFrame. Since the
# generated dataset is deterministic (fixed random seed), recomputing it on
# every widget interaction would be unnecessary.
@st.cache_data
def make_data():
    """Create a reproducible, row-level synthetic marketing dataset.

    Each row represents one month + channel + generated ad-set combination.
    Metrics are simulated, not sourced from a real advertising platform.
    """
    # A fixed seed makes the demo reproducible: rerunning the app generates
    # the same synthetic values rather than a different dataset each time.
    rng = np.random.default_rng(42)
    # The reference dashboard covers January through December 2023.
    # 'MS' means month-start frequency, so each record is dated on the first
    # day of its corresponding month.
    months = pd.date_range("2023-01-01", "2023-12-01", freq="MS")
    channels = ["Programmatic", "Paid Search", "Paid Social", "Organic"]
    sources = ["Amazon Ad Server (Sizmek)", "StackAdapt", "LinkedIn Ads", "Facebook",
               "Google Display & Video 360", "Bing Ads (Microsoft Advertising)", "Google Search Ads 360"]
    campaigns = [
        "Business-focused zero tolerance architecture",
        "Persistent 24/7 attitude",
        "Integrated dedicated contingency",
        "Profound intangible policy",
        "Centralized modular throughput",
        "Automated uniform software",
        "Cross-platform static hierarchy",
        "Networked value-added time-frame",
    ]
    # Each generated record is appended to this list and converted to a
    # DataFrame after all combinations have been generated.
    rows = []

    # These values are illustrative monthly trend weights inspired by the
    # shape of the reference chart. They are stored in each record as
    # 'trend_weight', but the current dashboard chart is calculated from the
    # generated spend metric instead. They are retained for future extensions.
    base = {
        "Programmatic": [6.2,4.6,7.7,4.8,9.4,5.3,7.5,12.5,8.1,5.3,6.5,7.1],
        "Paid Search":  [2.5,4.8,8.5,3.4,2.9,3.1,4.4,4.5,2.9,7.9,4.0,7.0],
        "Paid Social":  [1.2,.8,2.1,4.3,2.9,3.7,4.9,5.0,.8,3.8,1.5,2.2],
        "Organic":      [.08,.07,.09,.08,.10,.09,.11,.10,.08,.09,.10,.11],
    }
    # Generate 12 months x 4 channels x 8 ad sets = 384 synthetic rows.
    # mi and ci are zero-based month/channel positions; j is the ad-set number.
    for mi, month in enumerate(months):
        for ci, channel in enumerate(channels):
            for j in range(1, 9):
                source = sources[(j + ci + mi) % len(sources)]
                campaign = campaigns[(j + mi + ci) % len(campaigns)]
                # Simulate impressions around a channel-dependent average.
                # max() prevents implausibly low or negative impression counts.
                impressions = max(25000, int(rng.normal(190000 + ci*22000, 35000)))
                # CTR is simulated as a proportion (e.g. 0.104 = 10.4%).
                # np.clip constrains generated values to the range 6.5%-14.5%.
                ctr = float(np.clip(rng.normal([.104,.106,.103,.106][ci], .012), .065, .145))
                # Clicks are derived from impressions and the simulated CTR.
                clicks = int(impressions * ctr)
                # Spend is simulated from clicks multiplied by a random
                # cost-per-click between 2.20 and 4.80 currency units.
                spend = float(clicks * rng.uniform(2.2, 4.8))
                # Conversions are derived from clicks using a simulated
                # conversion probability between 7.5% and 11.5%.
                conversions = max(1, int(clicks * rng.uniform(.075,.115)))
                rows.append({
                    "date": month, "channel": channel, "source": source, "campaign": campaign,
                    "ad_set": f"{channel} | Ad Set {j:02d}", "impressions": impressions,
                    "clicks": clicks, "spend": spend, "conversions": conversions,
                    "video_views": int(impressions * rng.uniform(.18,.32)),
                    "trend_weight": base[channel][mi] * rng.uniform(.85,1.15),
                })
    # Convert the list of dictionaries into the table used by the app.
    return pd.DataFrame(rows)


# Generate (or retrieve from Streamlit's cache) the complete demo dataset.
df = make_data()

# ---------------------------------------------------------------------------
# LEFT NAVIGATION SIDEBAR
# ---------------------------------------------------------------------------
# The radio control imitates the navigation menu in the screenshot.
# At this stage, selecting a page changes the selected menu item only; the
# dashboard content remains the Executive Summary layout. Additional pages
# can be implemented by branching on the value stored in `page`.
with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-dot">im</span>improvado</div>', unsafe_allow_html=True)
    st.markdown("<br><div class='small-muted'>Marketing Insights</div>", unsafe_allow_html=True)
    page = st.radio(
        "Navigation",
        ["Executive Summary", "Channel Performance", "Channel Segments & Trends",
         "Paid Ads x Google Analytics", "Paid Search", "Paid Social",
         "Search Engine Opt.", "Organic Social", "Programmatic", "eCommerce"],
        index=0,
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("### ❔ Need Help?")
    st.caption("Contact Improvado")
    st.caption("Data Source Dictionary")
    st.caption("MCDM Dictionary")
    st.caption("Improvado? Ask AI")

# ---------------------------------------------------------------------------
# TOP FILTER BAR
# ---------------------------------------------------------------------------
# These controls allow the user to filter the synthetic dataset. Streamlit
# automatically reruns the script whenever a widget value changes.
head_cols = st.columns([1.15, 1.05, 1.05, 1.05, 1.2])
with head_cols[0]:
    st.markdown('<div class="topbar" style="padding:13px 14px"><b>improvado</b></div>', unsafe_allow_html=True)
with head_cols[1]:
    selected_source = st.selectbox("Data Source", ["All Sources"] + sorted(df.source.unique().tolist()))
with head_cols[2]:
    selected_channel = st.selectbox("Channel", ["All Channels"] + df.channel.unique().tolist())
with head_cols[3]:
    selected_campaign = st.selectbox("Campaign", ["All Campaigns"] + sorted(df.campaign.unique().tolist()))
with head_cols[4]:
    selected_adset = st.selectbox("Ad Set", ["All Ad Sets"] + sorted(df.ad_set.unique().tolist()))

date_col, _ = st.columns([1.1, 4])
with date_col:
    date_range = st.date_input("Date Range", value=(date(2023,1,1), date(2023,12,31)),
                               min_value=date(2023,1,1), max_value=date(2023,12,31))

# ---------------------------------------------------------------------------
# FILTER THE DATASET
# ---------------------------------------------------------------------------
# Start from a copy so the original cached DataFrame remains unchanged.
# Each selected filter narrows the rows included in the metrics, chart, and
# tables below. The "All ..." option skips that particular filter.
filtered = df.copy()
if selected_source != "All Sources": filtered = filtered[filtered.source == selected_source]
if selected_channel != "All Channels": filtered = filtered[filtered.channel == selected_channel]
if selected_campaign != "All Campaigns": filtered = filtered[filtered.campaign == selected_campaign]
if selected_adset != "All Ad Sets": filtered = filtered[filtered.ad_set == selected_adset]
# Streamlit returns a tuple when both date endpoints have been selected.
# Compare date-only values so the full selected final day is included.
if isinstance(date_range, tuple) and len(date_range) == 2:
    filtered = filtered[(filtered.date.dt.date >= date_range[0]) & (filtered.date.dt.date <= date_range[1])]
# Avoid division-by-zero and empty-chart issues when the filter combination
# produces no rows. st.stop() halts the current script run after the warning.
if filtered.empty:
    st.warning("No synthetic records match these filters. Try widening the selections.")
    st.stop()

# ---------------------------------------------------------------------------
# KPI CALCULATIONS
# ---------------------------------------------------------------------------
# All headline metrics are recalculated from the currently filtered rows.
# The formulas use aggregate totals (rather than averaging row-level rates):
#   CTR = total clicks / total impressions
#   CPM = total spend / total impressions * 1,000
#   CPC = total spend / total clicks
#   Conversion rate = total conversions / total clicks
spend = filtered.spend.sum()
impressions = filtered.impressions.sum()
clicks = filtered.clicks.sum()
conversions = filtered.conversions.sum()
views = filtered.video_views.sum()
ctr = clicks / impressions if impressions else 0
cpm = spend / impressions * 1000 if impressions else 0
cpc = spend / clicks if clicks else 0
cvr = conversions / clicks if clicks else 0

# Monthly aggregates supply the small sparklines shown beneath each KPI.
# Grouping with 'MS' places all records in their calendar month.
monthly = filtered.groupby(pd.Grouper(key="date", freq="MS")).agg(
    spend=("spend","sum"), impressions=("impressions","sum"), clicks=("clicks","sum"),
    conversions=("conversions","sum"), video_views=("video_views","sum")
).reset_index()

def money(v):
    """Format a monetary value using M/K suffixes for compact KPI cards."""
    if v >= 1e6: return f"${v/1e6:.2f}M"
    if v >= 1e3: return f"${v/1e3:.1f}K"
    return f"${v:,.0f}"

def compact(v):
    """Format a count using M/K suffixes (e.g. 12500 -> '12.5K')."""
    if v >= 1e6: return f"{v/1e6:.1f}M"
    if v >= 1e3: return f"{v/1e3:.1f}K"
    return f"{v:,.0f}"

def sparkline(values, color="#9148d8"):
    """Return a small inline SVG line chart for a sequence of values.

    Values are normalized to the vertical range of the SVG. This is a visual
    trend indicator only; it intentionally has no axes or numeric labels.
    The result is embedded in a KPI card using Streamlit's HTML rendering.
    """
    vals = np.asarray(values, dtype=float)
    if len(vals) < 2: vals = np.array([0, *vals])
    lo, hi = vals.min(), vals.max()
    norm = (vals - lo) / (hi - lo if hi != lo else 1)
    pts = " ".join(f"{i/(len(vals)-1)*100:.1f},{30-n*26:.1f}" for i,n in enumerate(norm))
    return f'<svg class="spark" viewBox="0 0 100 34" preserveAspectRatio="none"><polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.8"/></svg>'

# KPI card data is kept in one list so the four-column layout can be
# generated with a small loop rather than duplicating the card markup.
#
# NOTE: The delta strings below are fixed illustrative labels copied from the
# original mock-up. They are not calculated from a prior comparison period.
# The boolean controls whether the delta is styled green (True) or red (False).
kpis = [
    ("Spend", money(spend), "+ 4.9%", monthly.spend, True),
    ("CPM", money(cpm), "+ 1.28%", monthly.impressions, False),
    ("CTR", f"{ctr*100:.1f}%", "+ 0.08%", monthly.clicks, True),
    ("CPC", money(cpc), "- $18.34", monthly.spend, False),
    ("Video Views", compact(views), "+ 993.0", monthly.video_views, True),
    ("Impressions", compact(impressions), "+ 937.0", monthly.impressions, True),
    ("Conversions", f"{conversions:,.0f}", "+ 36.0", monthly.conversions, True),
    ("Conversion Rate", f"{cvr*100:.1f}%", "+ 0.27%", monthly.conversions, True),
]
for start in (0,4):
    cols = st.columns(4, gap="medium")
    for col, item in zip(cols, kpis[start:start+4]):
        label, value, delta, series, positive = item
        with col:
            st.markdown(f"""
            <div class="kpi">
              <div class="kpi-label">{label}</div>
              <div class="kpi-value">{value}</div>
              <div class="kpi-delta {'up' if positive else 'down'}">⬆ {delta}</div>
              {sparkline(series)}
            </div>""", unsafe_allow_html=True)

st.write("")

# ---------------------------------------------------------------------------
# MAIN DASHBOARD BODY: TIME-SERIES CHART AND SUMMARY TABLES
# ---------------------------------------------------------------------------
# The wide left column contains the monthly channel chart. The narrower right
# column stacks three compact summary tables, matching the reference layout.
left, right = st.columns([2.05, 1.25], gap="medium")

with left:
    st.markdown('<div class="panel"><div class="panel-title">Channel Performance Over Time</div>', unsafe_allow_html=True)
    # Aggregate spend by month and channel. The chart therefore reflects the
    # currently selected filters and plots total monthly spend per channel.
    channel_month = filtered.groupby(["date","channel"]).spend.sum().reset_index()
    fig = go.Figure()
    # Fixed series colors mirror the reference image.
    colors = {"Programmatic":"#843bd1", "Paid Search":"#f052a8", "Paid Social":"#4cc6e9", "Organic":"#f28a36"}
    for channel in ["Programmatic","Paid Search","Paid Social","Organic"]:
        d = channel_month[channel_month.channel == channel]
        if not d.empty:
            fig.add_trace(go.Scatter(x=d.date, y=d.spend, mode="lines", name=channel,
                                     line=dict(color=colors[channel], width=2.2)))
    fig.update_layout(
        height=405, margin=dict(l=10,r=10,t=10,b=10), paper_bgcolor="white", plot_bgcolor="white",
        legend=dict(orientation="h", y=1.08, x=0, font=dict(size=11)),
        xaxis=dict(showgrid=True, gridcolor="#ededf1", tickformat="%b %Y", title=None),
        yaxis=dict(showgrid=True, gridcolor="#ededf1", title=None, tickformat="~s"),
        font=dict(family="Inter, sans-serif", color="#4b4854", size=11),
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    st.markdown('</div>', unsafe_allow_html=True)

def table_panel(title, data, columns, formats=None):
    """Render a titled white panel containing a formatted Streamlit table.

    Parameters
    ----------
    title : str
        Heading displayed above the table.
    data : pandas.DataFrame
        Source table containing the requested columns.
    columns : list[str]
        Columns to display, in display order.
    formats : dict[str, callable] | None
        Optional mapping from column name to a formatting function. Formatting
        is applied to a copy so the source DataFrame retains numeric values.
    """
    st.markdown(f'<div class="panel"><div class="panel-title">{title}</div>', unsafe_allow_html=True)
    view = data[columns].copy()
    if formats:
        for col, fmt in formats.items():
            view[col] = view[col].map(fmt)
    st.dataframe(view, hide_index=True, use_container_width=True, height=min(280, 42+len(view)*35))
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    # CHANNEL PERFORMANCE
    # Aggregate impressions, clicks, and spend by channel. CTR is calculated
    # from the aggregated totals, which correctly weights channels by volume.
    ch = filtered.groupby("channel").agg(
        Impressions=("impressions","sum"), Clicks=("clicks","sum"), Spend=("spend","sum")
    ).reset_index().rename(columns={"channel":"Channel"})
    ch["CTR"] = ch.Clicks / ch.Impressions * 100
    # Placeholder percentage changes for visual resemblance to the mock-up.
    # Replace these with real period-over-period calculations when a previous
    # comparison period is added to the dataset.
    ch["% Δ"] = np.linspace(-4.2, 30.7, len(ch))
    ch = ch.rename(columns={"Impressions":"Impressions","CTR":"CTR"})
    table_panel("◉  Channel Performance", ch, ["Channel","Impressions","% Δ","CTR"],
                {"Impressions":compact, "% Δ":lambda x:f"{x:+.1f}%", "CTR":lambda x:f"{x:.2f}%"})

    # DATA SOURCE PERFORMANCE
    # Aggregate by advertising/data source, calculate CTR, and keep the seven
    # sources with the largest impression volume for a compact table.
    src = filtered.groupby("source").agg(Impressions=("impressions","sum"), Clicks=("clicks","sum")).reset_index()
    src["CTR"] = src.Clicks / src.Impressions * 100
    # As above, these percentage deltas are mock-up placeholders, not measured
    # comparisons against a previous period.
    src["% Δ"] = np.linspace(-23.6, 201.0, len(src))
    src = src.sort_values("Impressions", ascending=False).head(7)
    table_panel("◉  Data Source Performance", src, ["source","Impressions","% Δ","CTR"],
                {"Impressions":compact, "% Δ":lambda x:f"{x:+.1f}%", "CTR":lambda x:f"{x:.2f}%"})

    # CAMPAIGN PERFORMANCE
    # Rank campaigns by impression volume and display the top eight.
    camp = filtered.groupby("campaign").agg(
        Impressions=("impressions","sum"), Clicks=("clicks","sum")
    ).reset_index()
    camp["CTR"] = camp.Clicks / camp.Impressions * 100
    camp = camp.sort_values("Impressions", ascending=False).head(8)
    table_panel("◉  Campaign Performance", camp, ["campaign","Impressions","CTR"],
                {"Impressions":compact, "CTR":lambda x:f"{x:.2f}%"})

# Always disclose that this is a demonstration. The dashboard's figures are
# generated locally and must not be interpreted as real campaign performance.
st.caption("Demo dashboard • All figures are randomly generated synthetic marketing data, not real campaign results.")
