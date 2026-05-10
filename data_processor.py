"""
data_processor.py  –  Member 2: Data Processing & Analysis
Cleans stock data, adds computed indicators, and prepares display tables.
"""

import pandas as pd
import numpy as np


def clean_and_enrich(df: pd.DataFrame) -> pd.DataFrame:
    """
    - Drop rows with all-NaN prices
    - Round numeric columns
    - Add computed indicators:
        · Daily Change ($ and %)
        · 7-day Moving Average
        · 20-day Moving Average
        · Bollinger Bands (20-day, ±2σ)
    """
    df = df.copy()

    # Drop rows where Close is missing
    df.dropna(subset=["Close"], inplace=True)

    # Round OHLCV
    for col in ["Open", "High", "Low", "Close"]:
        if col in df.columns:
            df[col] = df[col].round(4)
    if "Volume" in df.columns:
        df["Volume"] = df["Volume"].fillna(0).astype(int)

    # Daily change
    df["Daily Change ($)"] = (df["Close"] - df["Open"]).round(4)
    df["Daily Change (%)"] = ((df["Close"] - df["Open"]) / df["Open"] * 100).round(2)

    # Moving averages
    df["MA7"]  = df["Close"].rolling(window=7,  min_periods=1).mean().round(4)
    df["MA20"] = df["Close"].rolling(window=20, min_periods=1).mean().round(4)

    # Bollinger Bands
    df["BB_mid"]   = df["Close"].rolling(window=20, min_periods=1).mean()
    rolling_std    = df["Close"].rolling(window=20, min_periods=1).std()
    df["BB_upper"] = (df["BB_mid"] + 2 * rolling_std).round(4)
    df["BB_lower"] = (df["BB_mid"] - 2 * rolling_std).round(4)
    df["BB_mid"]   = df["BB_mid"].round(4)

    return df


def format_for_display(df: pd.DataFrame) -> pd.DataFrame:
    """Return a clean table suitable for st.dataframe()."""
    cols = ["Open", "High", "Low", "Close", "Volume",
            "Daily Change ($)", "Daily Change (%)", "MA7", "MA20"]
    display = df[[c for c in cols if c in df.columns]].copy()
    display.index = display.index.strftime("%Y-%m-%d")
    display.index.name = "Date"
    return display.iloc[::-1]  # most recent first


def period_stats(df: pd.DataFrame, currency: str = "USD") -> dict:
    """Compute summary statistics for the selected period."""
    if df.empty:
        return {"high": "—", "low": "—", "avg_vol": "—", "change": "—", "change_pct": "—"}

    high    = df["High"].max()
    low     = df["Low"].min()
    avg_vol = df["Volume"].mean()
    start   = df["Close"].iloc[0]
    end     = df["Close"].iloc[-1]
    change  = end - start
    chg_pct = (change / start * 100) if start else 0

    def fmt_vol(v):
        if v >= 1e9: return f"{v/1e9:.2f}B"
        if v >= 1e6: return f"{v/1e6:.2f}M"
        if v >= 1e3: return f"{v/1e3:.0f}K"
        return str(int(v))

    return {
        "high":       f"${high:,.2f}",
        "low":        f"${low:,.2f}",
        "avg_vol":    fmt_vol(avg_vol),
        "change":     f"${change:+.2f}",
        "change_pct": f"{chg_pct:+.2f}%",
    }
