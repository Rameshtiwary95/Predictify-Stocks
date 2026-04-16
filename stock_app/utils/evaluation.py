"""Metrics and leaderboard helpers."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, mean_squared_error, r2_score


def regression_metrics(y_true: Any, y_pred: Any) -> dict[str, float]:
    """Compute shared regression metrics."""
    y_true_array = np.asarray(y_true, dtype=float)
    y_pred_array = np.asarray(y_pred, dtype=float)

    return {
        "MAE": float(mean_absolute_error(y_true_array, y_pred_array)),
        "RMSE": float(np.sqrt(mean_squared_error(y_true_array, y_pred_array))),
        "R2": float(r2_score(y_true_array, y_pred_array)),
    }


def classification_metrics(y_true: Any, y_pred: Any) -> dict[str, float]:
    """Compute shared classification metrics."""
    return {
        "Accuracy": float(accuracy_score(y_true, y_pred)),
        "F1": float(f1_score(y_true, y_pred, average="weighted")),
    }


def create_price_leaderboard(regression_df: pd.DataFrame, lstm_result: dict[str, Any] | None) -> pd.DataFrame:
    """Merge classical regression results with the optional LSTM row."""
    leaderboard = regression_df.copy()

    if lstm_result and lstm_result.get("available") and lstm_result.get("metrics"):
        lstm_metrics = lstm_result["metrics"]
        leaderboard = pd.concat(
            [
                leaderboard,
                pd.DataFrame(
                    [
                        {
                            "Model": "LSTM",
                            "MAE": lstm_metrics["MAE"],
                            "RMSE": lstm_metrics["RMSE"],
                            "R2": lstm_metrics["R2"],
                        }
                    ]
                ),
            ],
            ignore_index=True,
        )

    leaderboard = leaderboard.sort_values(by="RMSE", ascending=True).reset_index(drop=True)
    return leaderboard
