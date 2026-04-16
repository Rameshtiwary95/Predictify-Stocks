"""Optional TensorFlow / Keras LSTM model for time-series forecasting."""

from __future__ import annotations

import os
from typing import Any

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

from stock_app.data import get_next_trading_day
from stock_app.utils.evaluation import regression_metrics

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

try:
    import tensorflow as tf
    from tensorflow.keras.callbacks import EarlyStopping
    from tensorflow.keras.layers import Dense, Dropout, Input, LSTM
    from tensorflow.keras.models import Sequential
except ModuleNotFoundError:
    tf = None
    EarlyStopping = None
    Dense = Dropout = Input = LSTM = Sequential = None


def tensorflow_available() -> bool:
    """Return whether TensorFlow is available in the current environment."""
    return tf is not None


def _build_sequences(series: np.ndarray, lookback: int) -> tuple[np.ndarray, np.ndarray]:
    X, y = [], []
    for index in range(lookback, len(series)):
        X.append(series[index - lookback : index, 0])
        y.append(series[index, 0])
    return np.array(X), np.array(y)


def train_lstm_model(
    data: pd.DataFrame,
    lookback: int = 30,
    test_ratio: float = 0.2,
    epochs: int = 15,
    batch_size: int = 16,
) -> dict[str, Any]:
    """Train an LSTM on the close price series and evaluate it."""
    if not tensorflow_available():
        return {
            "available": False,
            "status": "TensorFlow is not installed. On Python 3.13, use a Python 3.11/3.12 environment to enable LSTM training.",
        }

    if len(data) <= lookback + 20:
        return {"available": False, "status": "Not enough history to train the LSTM model."}

    np.random.seed(42)
    tf.keras.utils.set_random_seed(42)

    close_values = data[["Close"]].astype(float).values
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_close = scaler.fit_transform(close_values)
    X, y = _build_sequences(scaled_close, lookback)

    if len(X) < 10:
        return {"available": False, "status": "Sequence generation produced too few training samples."}

    split_index = max(int(len(X) * (1 - test_ratio)), 1)
    split_index = min(split_index, len(X) - 1)

    X_train, X_test = X[:split_index], X[split_index:]
    y_train, y_test = y[:split_index], y[split_index:]
    X_train = X_train.reshape((X_train.shape[0], X_train.shape[1], 1))
    X_test = X_test.reshape((X_test.shape[0], X_test.shape[1], 1))

    model = Sequential(
        [
            Input(shape=(lookback, 1)),
            LSTM(64, return_sequences=True),
            Dropout(0.2),
            LSTM(32),
            Dropout(0.2),
            Dense(1),
        ]
    )
    model.compile(optimizer="adam", loss="mse")

    callbacks = []
    validation_split = 0.1 if len(X_train) > 40 else 0.0
    if validation_split:
        callbacks.append(EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True))

    history = model.fit(
        X_train,
        y_train,
        epochs=epochs,
        batch_size=batch_size,
        validation_split=validation_split,
        callbacks=callbacks,
        verbose=0,
    )

    y_pred_scaled = model.predict(X_test, verbose=0)
    y_test_actual = scaler.inverse_transform(y_test.reshape(-1, 1)).flatten()
    y_pred_actual = scaler.inverse_transform(y_pred_scaled).flatten()
    metrics = regression_metrics(y_test_actual, y_pred_actual)

    test_dates = data["Date"].iloc[lookback + split_index : lookback + split_index + len(y_test_actual)]

    return {
        "available": True,
        "status": "ok",
        "model": model,
        "scaler": scaler,
        "lookback": lookback,
        "history": history.history,
        "metrics": metrics,
        "test_dates": test_dates.reset_index(drop=True),
        "y_test": pd.Series(y_test_actual),
        "y_pred": y_pred_actual,
    }


def forecast_lstm_future(lstm_result: dict[str, Any], data: pd.DataFrame, forecast_days: int = 7) -> pd.DataFrame:
    """Forecast future closes recursively using the trained LSTM."""
    if not lstm_result.get("available"):
        return pd.DataFrame(columns=["Date", "Predicted_Close"])

    model = lstm_result["model"]
    scaler = lstm_result["scaler"]
    lookback = lstm_result["lookback"]

    scaled_series = scaler.transform(data[["Close"]].astype(float).values).flatten().tolist()
    rolling_window = scaled_series[-lookback:]
    forecast_rows: list[dict[str, float]] = []
    next_date = pd.Timestamp(data["Date"].iloc[-1])

    for _ in range(forecast_days):
        X_input = np.array(rolling_window[-lookback:]).reshape(1, lookback, 1)
        next_scaled = float(model.predict(X_input, verbose=0)[0][0])
        rolling_window.append(next_scaled)

        next_close = float(scaler.inverse_transform([[next_scaled]])[0][0])
        next_date = get_next_trading_day(next_date)
        forecast_rows.append({"Date": next_date, "Predicted_Close": next_close})

    return pd.DataFrame(forecast_rows)
