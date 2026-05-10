"""
visualizer.py  –  Member 3: Visualization Developer
Builds interactive Plotly charts: candlestick/line price chart & volume bar chart.
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


# ── Shared theme ─────────────────────────────────────────────────────────────────
THEME = dict(
    bg          = "#0a0e1a",
    paper_bg    = "#0a0e1a",
    grid_color  = "#1e2d4a",
    text_color  = "#94a3b8",
    up_color    = "#22c55e",
    down_color  = "#ef4444",
    line_color  = "#3b82f6",
    ma7_color   = "#f59e0b",
    ma20_color  = "#a855f7",
    bb_color    = "rgba(59,130,246,0.15)",
    font_family = "Space Mono, monospace",
)

def _base_layout(**kwargs):
    layout = dict(
        paper_bgcolor = THEME["paper_bg"],
        plot_bgcolor  = THEME["bg"],
        font          = dict(family=THEME["font_family"], color=THEME["text_color"], size=11),
        margin        = dict(l=10, r=10, t=50, b=10),
        legend        = dict(
            bgcolor     = "rgba(15,22,41,0.8)",
            bordercolor = THEME["grid_color"],
            borderwidth = 1,
            font        = dict(size=10),
        ),
        xaxis = dict(
            showgrid     = True,
            gridcolor    = THEME["grid_color"],
            gridwidth    = 0.5,
            zeroline     = False,
            color        = THEME["text_color"],
            tickfont     = dict(size=10),
        ),
        yaxis = dict(
            showgrid     = True,
            gridcolor    = THEME["grid_color"],
            gridwidth    = 0.5,
            zeroline     = False,
            color        = THEME["text_color"],
            tickfont     = dict(size=10),
            side         = "right",
        ),
    )
    for k, v in kwargs.items():
        if k in layout and isinstance(layout[k], dict) and isinstance(v, dict):
            layout[k].update(v)
        else:
            layout[k] = v
    return layout


def price_chart(df: pd.DataFrame, symbol: str, name: str) -> go.Figure:
    """
    Candlestick chart with:
      · MA7 and MA20 overlays
      · Bollinger Bands (shaded)
      · Range selector buttons
    """
    fig = go.Figure()

    # Bollinger Band fill
    if "BB_upper" in df.columns and "BB_lower" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_upper"],
            name="BB Upper", line=dict(color="rgba(59,130,246,0.3)", width=1, dash="dot"),
            showlegend=True,
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_lower"],
            name="BB Lower", line=dict(color="rgba(59,130,246,0.3)", width=1, dash="dot"),
            fill="tonexty", fillcolor=THEME["bb_color"],
            showlegend=True,
        ))

    # Candlestick
    fig.add_trace(go.Candlestick(
        x     = df.index,
        open  = df["Open"],
        high  = df["High"],
        low   = df["Low"],
        close = df["Close"],
        name  = symbol,
        increasing_line_color = THEME["up_color"],
        decreasing_line_color = THEME["down_color"],
        increasing_fillcolor  = THEME["up_color"],
        decreasing_fillcolor  = THEME["down_color"],
    ))

    # MA7
    if "MA7" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["MA7"],
            name="MA 7", line=dict(color=THEME["ma7_color"], width=1.5),
        ))

    # MA20
    if "MA20" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["MA20"],
            name="MA 20", line=dict(color=THEME["ma20_color"], width=1.5),
        ))

    layout = _base_layout(
        title=dict(
            text=f"<b>{symbol}</b> — Price History",
            font=dict(size=14, color="#e2e8f0"),
            x=0.01,
        ),
        xaxis_rangeslider_visible=False,
        height=480,
    )
    fig.update_layout(**layout)
    return fig


def volume_chart(df: pd.DataFrame, symbol: str) -> go.Figure:
    """
    Color-coded volume bar chart (green = up day, red = down day).
    Includes a 20-day average volume line.
    """
    colors = [
        THEME["up_color"] if c >= o else THEME["down_color"]
        for c, o in zip(df["Close"], df["Open"])
    ]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x     = df.index,
        y     = df["Volume"],
        name  = "Volume",
        marker_color = colors,
        marker_opacity = 0.8,
    ))

    # 20-day avg volume line
    avg_vol = df["Volume"].rolling(20, min_periods=1).mean()
    fig.add_trace(go.Scatter(
        x=df.index, y=avg_vol,
        name="Avg Volume (20d)",
        line=dict(color=THEME["ma20_color"], width=1.5, dash="dash"),
    ))

    layout = _base_layout(
        title=dict(
            text=f"<b>{symbol}</b> — Trading Volume",
            font=dict(size=14, color="#e2e8f0"),
            x=0.01,
        ),
        yaxis=dict(
            showgrid   = True,
            gridcolor  = THEME["grid_color"],
            zeroline   = False,
            color      = THEME["text_color"],
            tickformat = ".2s",
            side       = "right",
        ),
        height=340,
    )
    fig.update_layout(**layout)
    return fig
