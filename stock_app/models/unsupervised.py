"""Unsupervised learning helpers for clustering and anomaly detection."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from stock_app.data import DEFAULT_CLUSTER_SYMBOLS, build_modeling_dataset, load_stock_data


def detect_anomalies(data: pd.DataFrame, contamination: float = 0.03) -> pd.DataFrame:
    """Detect unusual market movements using Isolation Forest."""
    anomaly_data = data.copy()
    anomaly_features = anomaly_data[
        ["Daily_Return", "Volume_Change", "Volatility_5", "High_Low_Spread", "Open_Close_Spread"]
    ].replace([np.inf, -np.inf], np.nan)
    anomaly_features = anomaly_features.ffill().bfill()

    detector = IsolationForest(contamination=contamination, random_state=42)
    anomaly_data["Anomaly_Flag"] = detector.fit_predict(anomaly_features)
    anomaly_data["Anomaly_Score"] = detector.decision_function(anomaly_features)
    anomaly_data["Anomaly"] = anomaly_data["Anomaly_Flag"] == -1

    return anomaly_data


def _stock_profile(symbol: str, start_date: str, end_date: str) -> dict[str, Any] | None:
    raw_data = load_stock_data(stock_symbol=symbol, start_date=start_date, end_date=end_date)
    processed = build_modeling_dataset(raw_data)
    if processed.empty:
        return None

    returns = processed["Daily_Return"].dropna()
    if returns.empty:
        return None

    running_max = processed["Close"].cummax()
    drawdown = (processed["Close"] - running_max) / running_max

    return {
        "Symbol": symbol,
        "Mean_Return": float(returns.mean()),
        "Volatility": float(returns.std()),
        "Average_Volume": float(processed["Volume"].mean()),
        "Latest_RSI": float(processed["RSI_14"].iloc[-1]),
        "Latest_MACD": float(processed["MACD"].iloc[-1]),
        "Momentum": float((processed["Close"].iloc[-1] / processed["Close"].iloc[0]) - 1),
        "Max_Drawdown": float(drawdown.min()),
    }


def cluster_similar_stocks(
    selected_symbol: str,
    start_date: str,
    end_date: str,
    peer_symbols: list[str] | None = None,
    n_clusters: int = 3,
) -> pd.DataFrame:
    """Cluster a set of peer stocks based on return, risk, and momentum features."""
    universe = peer_symbols or DEFAULT_CLUSTER_SYMBOLS
    symbols = list(dict.fromkeys([selected_symbol.upper(), *[symbol.upper() for symbol in universe]]))

    profiles = [profile for profile in (_stock_profile(symbol, start_date, end_date) for symbol in symbols) if profile]
    if len(profiles) < 3:
        return pd.DataFrame()

    profile_df = pd.DataFrame(profiles)
    feature_columns = [
        "Mean_Return",
        "Volatility",
        "Average_Volume",
        "Latest_RSI",
        "Latest_MACD",
        "Momentum",
        "Max_Drawdown",
    ]

    transformer = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    transformed = transformer.fit_transform(profile_df[feature_columns])

    cluster_count = min(max(n_clusters, 2), len(profile_df))
    kmeans = KMeans(n_clusters=cluster_count, random_state=42, n_init=20)
    profile_df["Cluster"] = kmeans.fit_predict(transformed)

    return profile_df.sort_values(["Cluster", "Symbol"]).reset_index(drop=True)
