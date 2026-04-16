"""Data ingestion and feature engineering utilities."""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

try:
    import yfinance as yf
except ModuleNotFoundError:
    yf = None


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CLUSTER_SYMBOLS = [
    "AAPL",
    "MSFT",
    "GOOGL",
    "AMZN",
    "META",
    "NVDA",
    "TSLA",
    "NFLX",
    "JPM",
    "WMT",
]


def get_default_end_date() -> str:
    """Return tomorrow's date so Yahoo's exclusive end date includes today."""
    return (pd.Timestamp.now().normalize() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")


def get_next_trading_day(date_value: Any) -> pd.Timestamp:
    """Move the given date to the next business day."""
    return pd.Timestamp(date_value).normalize() + pd.offsets.BDay(1)


def _to_utc_timestamp(date_value: str) -> int:
    timestamp = pd.Timestamp(date_value)
    if timestamp.tzinfo is None:
        timestamp = timestamp.tz_localize("UTC")
    else:
        timestamp = timestamp.tz_convert("UTC")
    return int(timestamp.timestamp())


def _download_with_yahoo_chart_api(stock_symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    params = {
        "period1": _to_utc_timestamp(start_date),
        "period2": _to_utc_timestamp(end_date),
        "interval": "1d",
        "events": "history",
        "includeAdjustedClose": "true",
    }
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(stock_symbol)}?{urlencode(params)}"
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})

    try:
        with urlopen(request, timeout=20) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError):
        return pd.DataFrame()

    results = payload.get("chart", {}).get("result") or []
    if not results:
        return pd.DataFrame()

    result = results[0]
    timestamps = result.get("timestamp") or []
    if not timestamps:
        return pd.DataFrame()

    quote_items = (result.get("indicators", {}).get("quote") or [{}])[0]
    adj_close_items = (result.get("indicators", {}).get("adjclose") or [{}])[0]

    data = pd.DataFrame(
        {
            "Date": pd.to_datetime(timestamps, unit="s"),
            "Open": quote_items.get("open", []),
            "High": quote_items.get("high", []),
            "Low": quote_items.get("low", []),
            "Close": quote_items.get("close", []),
            "Volume": quote_items.get("volume", []),
        }
    )

    adjusted_close = adj_close_items.get("adjclose", [])
    if adjusted_close:
        data["Adj Close"] = adjusted_close
        ratio = np.where(
            data["Close"].notna() & (data["Close"] != 0),
            data["Adj Close"] / data["Close"],
            1.0,
        )
        for column in ["Open", "High", "Low", "Close"]:
            data[column] = data[column] * ratio
        data["Close"] = data["Adj Close"]
        data.drop(columns=["Adj Close"], inplace=True)

    return data


def _download_market_data(stock_symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    data = pd.DataFrame()

    if yf is not None:
        try:
            data = yf.download(
                stock_symbol,
                start=start_date,
                end=end_date,
                auto_adjust=True,
                progress=False,
            )
        except Exception:
            data = pd.DataFrame()

    if data.empty:
        data = _download_with_yahoo_chart_api(stock_symbol, start_date, end_date)

    return data


def _read_csv_source(csv_source: Any) -> pd.DataFrame:
    if isinstance(csv_source, (str, Path)):
        return pd.read_csv(csv_source)
    if isinstance(csv_source, bytes):
        return pd.read_csv(io.BytesIO(csv_source))
    return pd.read_csv(csv_source)


def sanitize_market_data(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize different OHLCV sources into a consistent schema."""
    if df is None or df.empty:
        return pd.DataFrame()

    cleaned = df.copy()
    if isinstance(cleaned.columns, pd.MultiIndex):
        cleaned.columns = cleaned.columns.get_level_values(0)

    rename_map = {
        "date": "Date",
        "open": "Open",
        "high": "High",
        "low": "Low",
        "close": "Close",
        "adj close": "Adj Close",
        "volume": "Volume",
    }
    cleaned.rename(columns={column: rename_map.get(str(column).strip().lower(), column) for column in cleaned.columns}, inplace=True)

    if "Date" not in cleaned.columns:
        cleaned = cleaned.reset_index()
        cleaned.rename(columns={cleaned.columns[0]: "Date"}, inplace=True)

    if "Close" not in cleaned.columns and "Adj Close" in cleaned.columns:
        cleaned["Close"] = cleaned["Adj Close"]

    if "Close" not in cleaned.columns:
        return pd.DataFrame()

    for column in ["Open", "High", "Low"]:
        if column not in cleaned.columns:
            cleaned[column] = cleaned["Close"]

    if "Volume" not in cleaned.columns:
        cleaned["Volume"] = 0.0

    keep_columns = ["Date", "Open", "High", "Low", "Close", "Volume"]
    cleaned = cleaned[keep_columns].copy()
    cleaned["Date"] = pd.to_datetime(cleaned["Date"], errors="coerce").dt.tz_localize(None)

    for column in ["Open", "High", "Low", "Close", "Volume"]:
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    cleaned.replace([np.inf, -np.inf], np.nan, inplace=True)
    cleaned.sort_values("Date", inplace=True)
    cleaned.drop_duplicates(subset="Date", keep="last", inplace=True)
    cleaned["Volume"] = cleaned["Volume"].fillna(0.0)
    cleaned.dropna(subset=["Date", "Close"], inplace=True)
    cleaned.reset_index(drop=True, inplace=True)

    return cleaned


def load_stock_data(
    stock_symbol: str = "AAPL",
    start_date: str = "2018-01-01",
    end_date: str | None = None,
    csv_source: Any | None = None,
) -> pd.DataFrame:
    """Load data either from yfinance / Yahoo or from an uploaded CSV."""
    end_date = end_date or get_default_end_date()

    if csv_source is not None:
        raw_data = _read_csv_source(csv_source)
    else:
        raw_data = _download_market_data(stock_symbol, start_date, end_date)

    return sanitize_market_data(raw_data)


def _calculate_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    delta = series.diff()
    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.rolling(window=window, min_periods=window).mean()
    avg_loss = losses.rolling(window=window, min_periods=window).mean()
    relative_strength = avg_gain / avg_loss.replace(0, np.nan)

    return 100 - (100 / (1 + relative_strength))


def add_technical_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add technical indicators and time-aware features."""
    features = sanitize_market_data(df)
    if features.empty:
        return pd.DataFrame()

    features[["Open", "High", "Low", "Close", "Volume"]] = (
        features[["Open", "High", "Low", "Close", "Volume"]].ffill().bfill()
    )

    for lag in [1, 2, 3, 5, 10]:
        features[f"Close_Lag_{lag}"] = features["Close"].shift(lag)
        features[f"Volume_Lag_{lag}"] = features["Volume"].shift(lag)

    for window in [5, 10, 20, 50]:
        features[f"MA_{window}"] = features["Close"].rolling(window).mean()

    features["EMA_12"] = features["Close"].ewm(span=12, adjust=False).mean()
    features["EMA_26"] = features["Close"].ewm(span=26, adjust=False).mean()
    features["MACD"] = features["EMA_12"] - features["EMA_26"]
    features["MACD_Signal"] = features["MACD"].ewm(span=9, adjust=False).mean()
    features["RSI_14"] = _calculate_rsi(features["Close"])

    features["Daily_Return"] = features["Close"].pct_change()
    features["Volume_Change"] = features["Volume"].pct_change()
    features["Volatility_5"] = features["Daily_Return"].rolling(5).std()
    features["Volatility_10"] = features["Daily_Return"].rolling(10).std()
    features["High_Low_Spread"] = features["High"] - features["Low"]
    features["Open_Close_Spread"] = features["Open"] - features["Close"]
    features["Price_Range_Pct"] = np.where(
        features["Close"].ne(0),
        (features["High"] - features["Low"]) / features["Close"],
        0.0,
    )
    features["Trend_Strength"] = features["EMA_12"] - features["MA_20"]
    features["DayOfWeek"] = features["Date"].dt.dayofweek
    features["Month"] = features["Date"].dt.month
    features["Quarter"] = features["Date"].dt.quarter

    features.replace([np.inf, -np.inf], np.nan, inplace=True)
    return features


def build_modeling_dataset(raw_data: pd.DataFrame, signal_threshold: float = 0.01) -> pd.DataFrame:
    """Create a clean regression and classification ready dataset."""
    featured = add_technical_features(raw_data)
    if featured.empty:
        return pd.DataFrame()

    numeric_columns = featured.select_dtypes(include=["number"]).columns
    featured[numeric_columns] = featured[numeric_columns].ffill().bfill()

    featured["Target"] = featured["Close"].shift(-1)
    featured["Future_Return"] = (featured["Target"] - featured["Close"]) / featured["Close"]
    featured["Signal"] = np.select(
        [featured["Future_Return"] > signal_threshold, featured["Future_Return"] < -signal_threshold],
        ["BUY", "SELL"],
        default="HOLD",
    )

    featured.replace([np.inf, -np.inf], np.nan, inplace=True)
    featured.dropna(inplace=True)
    featured.reset_index(drop=True, inplace=True)

    return featured


def get_feature_columns() -> list[str]:
    """Return the shared feature set used across classical ML models."""
    return [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume",
        "Close_Lag_1",
        "Close_Lag_2",
        "Close_Lag_3",
        "Close_Lag_5",
        "Close_Lag_10",
        "Volume_Lag_1",
        "Volume_Lag_2",
        "Volume_Lag_3",
        "Volume_Lag_5",
        "Volume_Lag_10",
        "MA_5",
        "MA_10",
        "MA_20",
        "MA_50",
        "EMA_12",
        "EMA_26",
        "MACD",
        "MACD_Signal",
        "RSI_14",
        "Daily_Return",
        "Volume_Change",
        "Volatility_5",
        "Volatility_10",
        "High_Low_Spread",
        "Open_Close_Spread",
        "Price_Range_Pct",
        "Trend_Strength",
        "DayOfWeek",
        "Month",
        "Quarter",
    ]
