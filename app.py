import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import backend
import data_processor
import visualizer

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StockScope",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Dark financial theme */
.stApp {
    background-color: #0a0e1a;
    color: #e2e8f0;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #0f1629;
    border-right: 1px solid #1e2d4a;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, #111827 0%, #1a2744 100%);
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    transition: transform 0.2s, box-shadow 0.2s;
}
.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(59,130,246,0.15);
}
.metric-label {
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    letter-spacing: 2px;
    color: #64748b;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.metric-value {
    font-family: 'Space Mono', monospace;
    font-size: 26px;
    font-weight: 700;
    color: #f1f5f9;
}
.metric-delta-pos { color: #22c55e; font-size: 13px; font-weight: 600; }
.metric-delta-neg { color: #ef4444; font-size: 13px; font-weight: 600; }

/* Section headers */
.section-header {
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    letter-spacing: 3px;
    color: #3b82f6;
    text-transform: uppercase;
    margin: 30px 0 15px 0;
    padding-bottom: 8px;
    border-bottom: 1px solid #1e3a5f;
}

/* Hero title */
.hero-title {
    font-family: 'Space Mono', monospace;
    font-size: 42px;
    font-weight: 700;
    background: linear-gradient(90deg, #3b82f6, #60a5fa, #93c5fd);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1px;
}
.hero-sub {
    color: #475569;
    font-size: 14px;
    letter-spacing: 1px;
    font-family: 'Space Mono', monospace;
}

/* Stock name badge */
.stock-badge {
    display: inline-block;
    background: linear-gradient(90deg, #1d4ed8, #2563eb);
    color: white;
    font-family: 'Space Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    padding: 4px 14px;
    border-radius: 20px;
    letter-spacing: 1px;
    margin-bottom: 6px;
}
.company-name {
    font-size: 28px;
    font-weight: 600;
    color: #e2e8f0;
    margin-bottom: 4px;
}
.company-meta {
    color: #64748b;
    font-size: 13px;
    font-family: 'Space Mono', monospace;
}

/* Input styling override */
.stTextInput > div > div > input {
    background-color: #111827;
    border: 1px solid #1e3a5f;
    color: #e2e8f0;
    font-family: 'Space Mono', monospace;
    letter-spacing: 2px;
    font-size: 18px;
    padding: 12px 16px;
    border-radius: 8px;
}
.stTextInput > div > div > input:focus {
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.2);
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #1d4ed8, #2563eb);
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Space Mono', monospace;
    font-size: 12px;
    letter-spacing: 1px;
    padding: 10px 24px;
    font-weight: 700;
    transition: all 0.2s;
}
.stButton > button:hover {
    background: linear-gradient(90deg, #2563eb, #3b82f6);
    box-shadow: 0 4px 20px rgba(59,130,246,0.4);
    transform: translateY(-1px);
}

/* Selectbox */
.stSelectbox > div > div {
    background-color: #111827;
    border: 1px solid #1e3a5f;
    color: #e2e8f0;
    border-radius: 8px;
}

/* Error / Warning */
.error-box {
    background: linear-gradient(135deg, #1f0a0a, #2d1515);
    border: 1px solid #7f1d1d;
    border-radius: 10px;
    padding: 16px 20px;
    color: #fca5a5;
    font-family: 'Space Mono', monospace;
    font-size: 13px;
}

/* Data table */
.stDataFrame { border-radius: 10px; overflow: hidden; }

/* Hide Streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="hero-title">Stock\nScope</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Market Analysis Terminal</div>', unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("### 🔍 Search")
    symbol_input = st.text_input(
        "Stock Symbol",
        value="AAPL",
        max_chars=10,
        help="Enter a valid stock ticker (e.g., AAPL, TSLA, MSFT)",
        label_visibility="collapsed",
        placeholder="e.g. AAPL",
    ).strip().upper()

    period_map = {
        "1 Week":  "7d",
        "1 Month": "1mo",
        "3 Months":"3mo",
        "6 Months":"6mo",
        "1 Year":  "1y",
    }
    period_label = st.selectbox("Time Period", list(period_map.keys()), index=1)
    period = period_map[period_label]

    search_clicked = st.button("⬡  Analyze", use_container_width=True)

    st.markdown("---")
    st.markdown("**Popular Tickers**")
    quick_cols = st.columns(2)
    quick_tickers = ["AAPL","MSFT","GOOGL","AMZN","TSLA","META","NVDA","BRK-B"]
    for i, ticker in enumerate(quick_tickers):
        with quick_cols[i % 2]:
            if st.button(ticker, key=f"quick_{ticker}", use_container_width=True):
                symbol_input = ticker
                search_clicked = True

    st.markdown("---")
    st.markdown('<span style="color:#334155;font-size:11px;font-family:\'Space Mono\',monospace;">Data via Yahoo Finance · yfinance</span>', unsafe_allow_html=True)


# ── Main area ───────────────────────────────────────────────────────────────────
if not symbol_input:
    st.markdown('<p class="section-header">Welcome</p>', unsafe_allow_html=True)
    st.info("Enter a stock symbol in the sidebar and click **Analyze** to begin.")
    st.stop()

# Fetch data
with st.spinner(f"Fetching data for **{symbol_input}**…"):
    info, error_info = backend.get_stock_info(symbol_input)
    hist, error_hist = backend.get_historical_data(symbol_input, period)

if error_info or error_hist or hist is None or hist.empty:
    err_msg = error_info or error_hist or "No data returned."
    st.markdown(f'<div class="error-box">⚠ &nbsp; {err_msg}</div>', unsafe_allow_html=True)
    st.stop()

# Process data
hist = data_processor.clean_and_enrich(hist)

# ── Company Header ───────────────────────────────────────────────────────────────
name    = info.get("longName") or info.get("shortName") or symbol_input
sector  = info.get("sector", "—")
country = info.get("country", "—")
currency= info.get("currency", "USD")

st.markdown(f'<div class="stock-badge">{symbol_input}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="company-name">{name}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="company-meta">{sector} &nbsp;·&nbsp; {country} &nbsp;·&nbsp; {currency}</div>', unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# ── Key Metrics ──────────────────────────────────────────────────────────────────
current_price = info.get("currentPrice") or info.get("regularMarketPrice") or hist["Close"].iloc[-1]
prev_close    = info.get("previousClose") or hist["Close"].iloc[-2] if len(hist) > 1 else current_price
change        = current_price - prev_close
change_pct    = (change / prev_close * 100) if prev_close else 0
mkt_cap_raw   = info.get("marketCap")
mkt_cap       = f"${mkt_cap_raw/1e12:.2f}T" if mkt_cap_raw and mkt_cap_raw >= 1e12 else (f"${mkt_cap_raw/1e9:.2f}B" if mkt_cap_raw else "—")
pe_ratio      = info.get("trailingPE", "—")
week_high     = info.get("fiftyTwoWeekHigh", hist["High"].max())
week_low      = info.get("fiftyTwoWeekLow",  hist["Low"].min())
volume        = info.get("regularMarketVolume") or hist["Volume"].iloc[-1]

delta_class = "metric-delta-pos" if change >= 0 else "metric-delta-neg"
delta_icon  = "▲" if change >= 0 else "▼"

metrics = [
    ("CURRENT PRICE", f"${current_price:,.2f}",
     f'<span class="{delta_class}">{delta_icon} {abs(change):.2f} ({abs(change_pct):.2f}%)</span>'),
    ("MARKET CAP",    mkt_cap,               None),
    ("P/E RATIO",     f"{pe_ratio:.2f}" if isinstance(pe_ratio, float) else pe_ratio, None),
    ("52W HIGH",      f"${week_high:,.2f}",  None),
    ("52W LOW",       f"${week_low:,.2f}",   None),
    ("VOLUME",        f"{int(volume):,}" if isinstance(volume, (int,float)) else volume, None),
]

cols = st.columns(len(metrics))
for col, (label, value, sub) in zip(cols, metrics):
    sub_html = sub if sub else ""
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {sub_html}
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts ───────────────────────────────────────────────────────────────────────
st.markdown('<p class="section-header">Price Trend — ' + period_label + '</p>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📈 Price Chart", "📊 Volume", "📋 Data Table"])

with tab1:
    fig = visualizer.price_chart(hist, symbol_input, name)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    fig2 = visualizer.volume_chart(hist, symbol_input)
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.markdown('<p class="section-header">Historical Data</p>', unsafe_allow_html=True)
    display_df = data_processor.format_for_display(hist)
    st.dataframe(display_df, use_container_width=True, height=400)

# ── Summary Stats ────────────────────────────────────────────────────────────────
st.markdown('<p class="section-header">Period Summary</p>', unsafe_allow_html=True)
stats = data_processor.period_stats(hist, currency)
s1, s2, s3, s4 = st.columns(4)
s1.metric("Period High",   stats["high"])
s2.metric("Period Low",    stats["low"])
s3.metric("Avg Volume",    stats["avg_vol"])
s4.metric("Price Change",  stats["change"], delta=stats["change_pct"])
