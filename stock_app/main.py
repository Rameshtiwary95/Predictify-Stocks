"""Streamlit dashboard for the upgraded stock prediction project."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from stock_app.data import (
    DEFAULT_CLUSTER_SYMBOLS,
    build_modeling_dataset,
    get_default_end_date,
    get_feature_columns,
    load_stock_data,
)
from stock_app.models import (
    cluster_similar_stocks,
    detect_anomalies,
    forecast_lstm_future,
    predict_latest_signal,
    predict_next_close,
    recursive_regression_forecast,
    train_classification_suite,
    train_lstm_model,
    train_regression_suite,
)
from stock_app.utils import (
    append_prediction_history,
    create_price_leaderboard,
    dataframe_to_csv_bytes,
    read_prediction_history,
)
from stock_app.utils.visualization import (
    plot_actual_vs_predicted,
    plot_anomalies,
    plot_classification_scores,
    plot_clusters,
    plot_forecast,
    plot_metric_bars,
    plot_price_and_indicators,
)


def apply_custom_theme() -> None:
    """Inject a light amount of custom styling for a clearer dashboard."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        .hero-panel {
            padding: 1.5rem 1.75rem;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(10,30,50,0.95), rgba(27,66,90,0.88));
            border: 1px solid rgba(255,255,255,0.08);
            margin-bottom: 1.2rem;
        }
        .hero-kicker {
            letter-spacing: 0.08em;
            text-transform: uppercase;
            font-size: 0.8rem;
            color: #8bd3dd;
            margin-bottom: 0.4rem;
        }
        .hero-title {
            font-size: 2.4rem;
            font-weight: 700;
            margin-bottom: 0.3rem;
        }
        .hero-copy {
            color: #c7d2da;
            font-size: 1rem;
            margin-bottom: 0;
        }
        .section-note {
            color: #94a3b8;
            font-size: 0.95rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def cached_prepare_dataset(
    stock_symbol: str,
    start_date: str,
    end_date: str,
    signal_threshold: float,
    csv_bytes: bytes | None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load raw market data and prepare the modeling dataset."""
    raw_data = load_stock_data(
        stock_symbol=stock_symbol,
        start_date=start_date,
        end_date=end_date,
        csv_source=csv_bytes,
    )
    processed_data = build_modeling_dataset(raw_data, signal_threshold=signal_threshold)
    return raw_data, processed_data


@st.cache_resource(show_spinner=False)
def cached_regression_models(data: pd.DataFrame, feature_columns: tuple[str, ...]):
    """Train and cache classical regression models."""
    return train_regression_suite(data.copy(), list(feature_columns))


@st.cache_resource(show_spinner=False)
def cached_classification_models(data: pd.DataFrame, feature_columns: tuple[str, ...]):
    """Train and cache buy / sell classifiers."""
    return train_classification_suite(data.copy(), list(feature_columns))


@st.cache_resource(show_spinner=False)
def cached_lstm_model(data: pd.DataFrame, lookback: int, epochs: int):
    """Train and cache the optional LSTM model."""
    return train_lstm_model(data.copy(), lookback=lookback, epochs=epochs)


@st.cache_data(show_spinner=False)
def cached_cluster_data(stock_symbol: str, start_date: str, end_date: str, peer_symbols: tuple[str, ...]):
    """Fetch and cluster peer stocks."""
    return cluster_similar_stocks(stock_symbol, start_date, end_date, list(peer_symbols))


def render_header(stock_symbol: str, data_source: str) -> None:
    """Render the top banner."""
    st.markdown(
        f"""
        <div class="hero-panel">
            <div class="hero-kicker">Academic Project Ready</div>
            <div class="hero-title">Production-Level Stock Intelligence Dashboard</div>
            <p class="hero-copy">
                Multi-model price forecasting, buy/sell classification, LSTM time-series learning,
                anomaly detection, and stock clustering for <strong>{stock_symbol}</strong>.
                Active data source: <strong>{data_source}</strong>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_signal_message(signal: str, expected_return_pct: float) -> None:
    """Display the latest action recommendation."""
    message = f"Latest model signal: {signal} | Expected next-session move: {expected_return_pct:.2f}%"
    if signal == "BUY":
        st.success(message)
    elif signal == "SELL":
        st.error(message)
    else:
        st.warning(message)


def render_project_notes() -> None:
    """Add a short explanation block suitable for viva discussions."""
    st.markdown(
        """
        **Project architecture**

        - `data/`: data collection, missing-value handling, technical indicators, and feature engineering.
        - `models/`: classical regression, buy/sell classification, optional LSTM forecasting, clustering, and anomaly detection.
        - `utils/`: evaluation metrics, CSV storage helpers, and reusable visualization functions.
        - `main.py`: Streamlit orchestration layer that turns the ML pipeline into an interactive dashboard.

        **Why this is academic-project ready**

        - Uses both statistical ML and deep learning so you can justify model comparison in viva.
        - Separates regression and classification because price prediction and trade-signal prediction solve different tasks.
        - Includes explainable indicators like MA, EMA, RSI, and MACD that are easy to discuss in a report.
        - Adds advanced analytics with clustering and anomaly detection to show depth beyond simple next-day prediction.
        """
    )


def run_dashboard() -> None:
    """Run the main Streamlit application."""
    st.set_page_config(page_title="Stock Intelligence Dashboard", page_icon=":bar_chart:", layout="wide")
    apply_custom_theme()

    st.sidebar.title("Project Controls")
    data_source = st.sidebar.radio("Data source", ["yfinance", "CSV upload"], horizontal=True)
    stock_symbol = st.sidebar.text_input("Ticker / label", value="AAPL").strip().upper() or "AAPL"

    uploaded_file = None
    if data_source == "CSV upload":
        uploaded_file = st.sidebar.file_uploader("Upload OHLCV CSV", type=["csv"])

    start_date = st.sidebar.date_input("Start date", value=pd.Timestamp("2018-01-01"))
    end_date = st.sidebar.date_input("End date", value=pd.Timestamp(get_default_end_date()))
    signal_threshold = st.sidebar.slider("Buy/Sell return threshold", min_value=0.005, max_value=0.030, value=0.010, step=0.005)
    forecast_days = st.sidebar.slider("Forecast horizon (days)", min_value=3, max_value=30, value=7)

    st.sidebar.markdown("### LSTM settings")
    train_lstm = st.sidebar.checkbox("Enable LSTM model", value=True)
    lstm_lookback = st.sidebar.slider("Lookback window", min_value=15, max_value=60, value=30, step=5)
    lstm_epochs = st.sidebar.slider("Training epochs", min_value=5, max_value=40, value=15, step=5)

    st.sidebar.markdown("### Clustering universe")
    peer_symbols = st.sidebar.multiselect(
        "Peer tickers",
        DEFAULT_CLUSTER_SYMBOLS,
        default=DEFAULT_CLUSTER_SYMBOLS[:6],
    )

    csv_bytes = uploaded_file.getvalue() if uploaded_file else None
    if data_source == "CSV upload" and csv_bytes is None:
        st.info("Upload a CSV file with at least `Date` and `Close` columns to start the analysis.")
        st.stop()

    with st.spinner("Loading and preparing market data..."):
        raw_data, data = cached_prepare_dataset(
            stock_symbol=stock_symbol,
            start_date=str(start_date),
            end_date=str(end_date),
            signal_threshold=signal_threshold,
            csv_bytes=csv_bytes,
        )

    if raw_data.empty or data.empty:
        st.error("No usable market data was found. Check the ticker, date range, or CSV schema.")
        st.stop()

    if len(data) < 80:
        st.warning("The dataset is small, so model stability may be limited. Use a longer history when possible.")

    feature_columns = tuple(column for column in get_feature_columns() if column in data.columns)

    with st.spinner("Training regression, classification, and analytics modules..."):
        regression_results = cached_regression_models(data, feature_columns)
        classification_results = cached_classification_models(data, feature_columns)
        lstm_results = (
            cached_lstm_model(data, lookback=lstm_lookback, epochs=lstm_epochs)
            if train_lstm
            else {"available": False, "status": "LSTM training disabled from the sidebar."}
        )

    anomaly_data = detect_anomalies(data)
    cluster_df = cached_cluster_data(stock_symbol, str(start_date), str(end_date), tuple(peer_symbols))

    price_leaderboard = create_price_leaderboard(regression_results["metrics"], lstm_results)
    best_price_model_name = str(price_leaderboard.iloc[0]["Model"])
    latest_feature_row = data[list(feature_columns)].tail(1)

    regression_next_close = predict_next_close(regression_results["best_model"], latest_feature_row)
    regression_forecast = recursive_regression_forecast(
        data,
        list(feature_columns),
        regression_results["best_model"],
        forecast_days=forecast_days,
    )

    lstm_forecast = forecast_lstm_future(lstm_results, data, forecast_days=forecast_days)
    if best_price_model_name == "LSTM" and not lstm_forecast.empty:
        next_close_prediction = float(lstm_forecast.iloc[0]["Predicted_Close"])
    else:
        next_close_prediction = regression_next_close

    latest_close = float(data.iloc[-1]["Close"])
    expected_return_pct = ((next_close_prediction - latest_close) / latest_close) * 100 if latest_close else 0.0

    if not classification_results.get("metrics", pd.DataFrame()).empty:
        best_classifier_name = classification_results["best_model_name"]
        predicted_signal = predict_latest_signal(classification_results["best_model"], latest_feature_row)
        classifier_row = classification_results["metrics"].iloc[0]
        classifier_accuracy = float(classifier_row["Accuracy"])
        classifier_f1 = float(classifier_row["F1"])
    else:
        best_classifier_name = "Unavailable"
        predicted_signal = "HOLD"
        classifier_accuracy = 0.0
        classifier_f1 = 0.0

    selected_cluster = "N/A"
    if not cluster_df.empty and stock_symbol in cluster_df["Symbol"].values:
        selected_cluster = str(cluster_df.loc[cluster_df["Symbol"] == stock_symbol, "Cluster"].iloc[0])

    data_source_label = "CSV upload" if data_source == "CSV upload" else "yfinance"
    render_header(stock_symbol, data_source_label)
    render_signal_message(predicted_signal, expected_return_pct)

    metric_columns = st.columns(5)
    metric_columns[0].metric("Rows Used", f"{len(data)}")
    metric_columns[1].metric("Latest Close", f"{latest_close:.2f}")
    metric_columns[2].metric("Best Price Model", best_price_model_name)
    metric_columns[3].metric("Best Signal Model", best_classifier_name)
    metric_columns[4].metric("Detected Anomalies", int(anomaly_data["Anomaly"].sum()))

    snapshot_columns = st.columns([2, 2, 3])
    snapshot_columns[0].metric("Predicted Next Close", f"{next_close_prediction:.2f}", delta=f"{expected_return_pct:.2f}%")
    snapshot_columns[1].metric("Classification F1", f"{classifier_f1:.3f}", delta=f"Accuracy {classifier_accuracy:.3f}")
    snapshot_columns[2].metric("Cluster", selected_cluster)

    if st.button("Save analysis snapshot to history", use_container_width=True):
        append_prediction_history(
            {
                "Timestamp": pd.Timestamp.now(),
                "Stock": stock_symbol,
                "Data_Source": data_source_label,
                "Rows_Used": len(data),
                "Best_Price_Model": best_price_model_name,
                "Best_Regression_Model": regression_results["best_model_name"],
                "Best_Classifier_Model": best_classifier_name,
                "Predicted_Next_Close": next_close_prediction,
                "Expected_Return_Pct": expected_return_pct,
                "Predicted_Signal": predicted_signal,
                "Regression_RMSE": float(regression_results["metrics"].iloc[0]["RMSE"]),
                "Classification_Accuracy": classifier_accuracy,
                "Classification_F1": classifier_f1,
                "Selected_Cluster": selected_cluster,
                "Anomaly_Count": int(anomaly_data["Anomaly"].sum()),
            }
        )
        st.success("Analysis snapshot saved to prediction_history.csv")

    overview_tab, regression_tab, lstm_tab, signal_tab, advanced_tab, report_tab = st.tabs(
        [
            "Overview",
            "Regression Models",
            "LSTM",
            "Buy/Sell Signals",
            "Advanced Analytics",
            "Report Pack",
        ]
    )

    with overview_tab:
        st.subheader("Preprocessed Price Trend")
        st.caption("Missing values are imputed, features are engineered, and scaling is handled inside model pipelines.")
        st.pyplot(plot_price_and_indicators(data, stock_symbol))

        preview_columns = ["Date", "Open", "High", "Low", "Close", "Volume", "MA_20", "EMA_12", "RSI_14", "MACD", "Signal"]
        st.dataframe(data[preview_columns].tail(15).round(4), use_container_width=True)

    with regression_tab:
        st.subheader("Regression Model Comparison")
        st.dataframe(price_leaderboard.round(4), use_container_width=True)

        chart_left, chart_right = st.columns(2)
        with chart_left:
            st.pyplot(plot_metric_bars(price_leaderboard, "RMSE", ascending=True))
        with chart_right:
            st.pyplot(plot_metric_bars(price_leaderboard, "MAE", ascending=True))

        st.pyplot(
            plot_actual_vs_predicted(
                regression_results["test_dates"],
                regression_results["y_test"],
                regression_results["best_predictions"],
                regression_results["best_model_name"],
                stock_symbol,
            )
        )

        st.subheader("Future Forecast")
        st.pyplot(
            plot_forecast(
                data,
                regression_forecast,
                stock_symbol,
                f"{regression_results['best_model_name']} forecast",
            )
        )
        st.dataframe(regression_forecast.round(4), use_container_width=True)

    with lstm_tab:
        st.subheader("Deep Learning with LSTM")
        if lstm_results.get("available"):
            lstm_metric_columns = st.columns(3)
            lstm_metric_columns[0].metric("LSTM RMSE", f"{lstm_results['metrics']['RMSE']:.4f}")
            lstm_metric_columns[1].metric("LSTM MAE", f"{lstm_results['metrics']['MAE']:.4f}")
            lstm_metric_columns[2].metric("LSTM R2", f"{lstm_results['metrics']['R2']:.4f}")

            st.pyplot(
                plot_actual_vs_predicted(
                    lstm_results["test_dates"],
                    lstm_results["y_test"],
                    lstm_results["y_pred"],
                    "LSTM",
                    stock_symbol,
                    title_prefix="LSTM Actual vs Predicted",
                )
            )

            if not lstm_forecast.empty:
                st.pyplot(plot_forecast(data, lstm_forecast, stock_symbol, "LSTM forecast"))
                st.dataframe(lstm_forecast.round(4), use_container_width=True)
        else:
            st.info(lstm_results.get("status", "LSTM output unavailable."))

    with signal_tab:
        st.subheader("Buy / Hold / Sell Classification")
        if classification_results.get("metrics", pd.DataFrame()).empty:
            st.info(classification_results.get("status", "Classification output unavailable."))
        else:
            st.dataframe(classification_results["metrics"].round(4), use_container_width=True)
            st.pyplot(plot_classification_scores(classification_results["metrics"]))
            render_signal_message(predicted_signal, expected_return_pct)

            signal_view = data[["Date", "Close", "Signal"]].tail(20).copy()
            signal_view["Close"] = signal_view["Close"].round(4)
            st.dataframe(signal_view, use_container_width=True)

    with advanced_tab:
        st.subheader("Anomaly Detection")
        st.caption("Isolation Forest flags unusual combinations of return, volatility, and volume changes.")
        st.pyplot(plot_anomalies(anomaly_data, stock_symbol))

        anomaly_table = anomaly_data.loc[anomaly_data["Anomaly"], ["Date", "Close", "Daily_Return", "Volume_Change", "Anomaly_Score"]]
        if anomaly_table.empty:
            st.info("No major anomalies were detected for the selected period.")
        else:
            st.dataframe(anomaly_table.tail(15).round(4), use_container_width=True)

        st.subheader("K-Means Stock Clustering")
        if cluster_df.empty:
            st.info("Cluster analysis could not be generated. Try a valid ticker and a wider date range.")
        else:
            st.pyplot(plot_clusters(cluster_df, stock_symbol))
            st.dataframe(cluster_df.round(4), use_container_width=True)

    with report_tab:
        st.subheader("Project Notes and Downloads")
        render_project_notes()

        history_df = read_prediction_history()
        if history_df.empty:
            st.caption("No saved history yet. Use the snapshot button above to store a run.")
        else:
            st.dataframe(history_df, use_container_width=True)

        download_columns = st.columns(4)
        download_columns[0].download_button(
            "Download processed data",
            data=dataframe_to_csv_bytes(data),
            file_name=f"{stock_symbol.lower()}_processed_data.csv",
            mime="text/csv",
        )
        download_columns[1].download_button(
            "Download price leaderboard",
            data=dataframe_to_csv_bytes(price_leaderboard),
            file_name=f"{stock_symbol.lower()}_price_models.csv",
            mime="text/csv",
        )
        download_columns[2].download_button(
            "Download regression forecast",
            data=dataframe_to_csv_bytes(regression_forecast),
            file_name=f"{stock_symbol.lower()}_forecast.csv",
            mime="text/csv",
        )
        download_columns[3].download_button(
            "Download history",
            data=dataframe_to_csv_bytes(history_df if not history_df.empty else pd.DataFrame()),
            file_name="prediction_history.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    run_dashboard()
