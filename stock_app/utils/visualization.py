"""Matplotlib-based plots used by the Streamlit dashboard."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd


def plot_price_and_indicators(data: pd.DataFrame, symbol: str):
    """Show the close trend together with MA, EMA, RSI, and MACD."""
    fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)

    axes[0].plot(data["Date"], data["Close"], label="Close", linewidth=2)
    axes[0].plot(data["Date"], data["MA_20"], label="MA 20", linestyle="--")
    axes[0].plot(data["Date"], data["EMA_12"], label="EMA 12", linestyle=":")
    axes[0].set_title(f"{symbol} Price Trend with Indicators")
    axes[0].set_ylabel("Price")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(data["Date"], data["RSI_14"], color="#8e44ad", label="RSI 14")
    axes[1].axhline(70, color="#c0392b", linestyle="--", linewidth=1)
    axes[1].axhline(30, color="#27ae60", linestyle="--", linewidth=1)
    axes[1].set_ylabel("RSI")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(data["Date"], data["MACD"], label="MACD", color="#2c3e50")
    axes[2].plot(data["Date"], data["MACD_Signal"], label="Signal", color="#e67e22")
    axes[2].set_ylabel("MACD")
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)

    plt.tight_layout()
    return fig


def plot_actual_vs_predicted(
    dates: pd.Series,
    actual: pd.Series,
    predicted,
    model_name: str,
    symbol: str,
    title_prefix: str = "Actual vs Predicted",
):
    """Plot actual values against predictions."""
    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(dates, actual, label="Actual", linewidth=2)
    ax.plot(dates, predicted, label=f"Predicted ({model_name})", linewidth=2)
    ax.set_title(f"{symbol} {title_prefix}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Close Price")
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig


def plot_metric_bars(metrics_df: pd.DataFrame, metric: str, ascending: bool = True):
    """Create a sorted model comparison bar chart."""
    ordered = metrics_df.sort_values(metric, ascending=ascending)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(ordered["Model"], ordered[metric], color="#1f77b4")
    ax.set_title(f"Model Comparison by {metric}")
    ax.set_ylabel(metric)
    ax.grid(True, axis="y", alpha=0.3)
    plt.xticks(rotation=12)
    plt.tight_layout()
    return fig


def plot_forecast(history_df: pd.DataFrame, forecast_df: pd.DataFrame, symbol: str, label: str):
    """Plot the recent historical close price together with the future forecast."""
    fig, ax = plt.subplots(figsize=(13, 5))
    recent_history = history_df.tail(120)
    ax.plot(recent_history["Date"], recent_history["Close"], label="Recent Close", linewidth=2)
    ax.plot(
        forecast_df["Date"],
        forecast_df["Predicted_Close"],
        label=label,
        marker="o",
        linewidth=2,
    )
    ax.set_title(f"{symbol} Future Price Forecast")
    ax.set_xlabel("Date")
    ax.set_ylabel("Predicted Close")
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig


def plot_classification_scores(metrics_df: pd.DataFrame):
    """Plot classification accuracy and F1 side by side."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    axes[0].bar(metrics_df["Model"], metrics_df["Accuracy"], color="#16a085")
    axes[0].set_title("Accuracy")
    axes[0].grid(True, axis="y", alpha=0.3)

    axes[1].bar(metrics_df["Model"], metrics_df["F1"], color="#8e44ad")
    axes[1].set_title("F1-score")
    axes[1].grid(True, axis="y", alpha=0.3)

    for axis in axes:
        axis.tick_params(axis="x", rotation=10)

    plt.tight_layout()
    return fig


def plot_anomalies(data: pd.DataFrame, symbol: str):
    """Highlight anomaly points over the close price trend."""
    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(data["Date"], data["Close"], label="Close", linewidth=2)

    anomaly_points = data[data["Anomaly"]]
    if not anomaly_points.empty:
        ax.scatter(
            anomaly_points["Date"],
            anomaly_points["Close"],
            color="#c0392b",
            s=50,
            label="Detected anomalies",
        )

    ax.set_title(f"{symbol} Anomaly Detection")
    ax.set_xlabel("Date")
    ax.set_ylabel("Close Price")
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig


def plot_clusters(cluster_df: pd.DataFrame, selected_symbol: str):
    """Visualize clustered peer stocks using return and volatility."""
    fig, ax = plt.subplots(figsize=(10, 5))

    scatter = ax.scatter(
        cluster_df["Mean_Return"],
        cluster_df["Volatility"],
        c=cluster_df["Cluster"],
        cmap="viridis",
        s=100,
        alpha=0.8,
    )
    ax.set_xlabel("Mean Daily Return")
    ax.set_ylabel("Volatility")
    ax.set_title("K-Means Stock Clusters")
    ax.grid(True, alpha=0.3)

    for _, row in cluster_df.iterrows():
        font_weight = "bold" if row["Symbol"] == selected_symbol else "normal"
        ax.annotate(row["Symbol"], (row["Mean_Return"], row["Volatility"]), weight=font_weight)

    fig.colorbar(scatter, ax=ax, label="Cluster")
    plt.tight_layout()
    return fig
