"""Model training helpers."""

from .classical import (
    predict_latest_signal,
    predict_next_close,
    recursive_regression_forecast,
    train_classification_suite,
    train_regression_suite,
)
from .deep_learning import forecast_lstm_future, tensorflow_available, train_lstm_model
from .unsupervised import cluster_similar_stocks, detect_anomalies

__all__ = [
    "cluster_similar_stocks",
    "detect_anomalies",
    "forecast_lstm_future",
    "predict_latest_signal",
    "predict_next_close",
    "recursive_regression_forecast",
    "tensorflow_available",
    "train_classification_suite",
    "train_lstm_model",
    "train_regression_suite",
]
