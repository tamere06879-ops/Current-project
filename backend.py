"""
backend.py  –  Member 1: API Integration + Core Logic
Handles yfinance calls, input validation, and error management.
"""

import yfinance as yf
import streamlit as st


def validate_symbol(symbol: str) -> tuple[bool, str]:
    """Return (is_valid, message)."""
    symbol = symbol.strip().upper()
    if not symbol:
        return False, "Stock symbol cannot be empty."
    if len(symbol) > 10:
        return False, "Symbol too long. Please enter a valid ticker (e.g., AAPL)."
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-")
    if not all(c in allowed for c in symbol):
        return False, f"Invalid characters in symbol '{symbol}'."
    return True, ""


@st.cache_data(ttl=300, show_spinner=False)
def get_stock_info(symbol: str) -> tuple[dict, str | None]:
    """
    Fetch stock metadata (name, price, market cap, etc.).
    Returns (info_dict, error_message_or_None).
    """
    valid, msg = validate_symbol(symbol)
    if not valid:
        return {}, msg

    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        # yfinance sometimes returns a minimal dict for bad symbols
        if not info or info.get("regularMarketPrice") is None and info.get("currentPrice") is None:
            # Try fetching a tiny history slice as a secondary check
            hist = ticker.history(period="5d")
            if hist.empty:
                return {}, f"No data found for symbol '{symbol}'. Please check the ticker."

        return info, None

    except Exception as exc:
        return {}, f"Error fetching info for '{symbol}': {exc}"


@st.cache_data(ttl=300, show_spinner=False)
def get_historical_data(symbol: str, period: str = "1mo") -> tuple:
    """
    Fetch OHLCV historical data.
    period options: 7d, 1mo, 3mo, 6mo, 1y
    Returns (DataFrame_or_None, error_message_or_None).
    """
    valid, msg = validate_symbol(symbol)
    if not valid:
        return None, msg

    # Map friendly period to yfinance period string
    period_map = {
        "7d":  ("7d",  "1d"),
        "1mo": ("1mo", "1d"),
        "3mo": ("3mo", "1d"),
        "6mo": ("6mo", "1d"),
        "1y":  ("1y",  "1d"),
    }
    yf_period, interval = period_map.get(period, ("1mo", "1d"))

    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=yf_period, interval=interval, auto_adjust=True)

        if hist is None or hist.empty:
            return None, f"No historical data found for '{symbol}' over the selected period."

        hist.index = hist.index.tz_localize(None)  # remove timezone for cleaner display
        return hist, None

    except Exception as exc:
        return None, f"Error fetching historical data for '{symbol}': {exc}"
