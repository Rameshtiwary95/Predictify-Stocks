"""Classical ML models for price regression and buy/sell classification."""

from __future__ import annotations

import os
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

from stock_app.data import add_technical_features, get_next_trading_day
from stock_app.utils.evaluation import classification_metrics, regression_metrics

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")


def _time_split(data: pd.DataFrame, test_ratio: float = 0.2) -> int:
    split_index = max(int(len(data) * (1 - test_ratio)), 1)
    return min(split_index, len(data) - 1)


def _scaled_pipeline(estimator: Any) -> Pipeline:
    return Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", estimator),
        ]
    )


def _tree_pipeline(estimator: Any) -> Pipeline:
    return Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("model", estimator),
        ]
    )


def build_regression_models() -> dict[str, Pipeline]:
    """Create the classical regression model suite."""
    return {
        "Linear Regression": _scaled_pipeline(LinearRegression()),
        "Decision Tree": _tree_pipeline(
            DecisionTreeRegressor(max_depth=10, min_samples_leaf=3, random_state=42)
        ),
        "Random Forest": _tree_pipeline(
            RandomForestRegressor(
                n_estimators=300,
                max_depth=14,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=1,
            )
        ),
        "K-Nearest Neighbors": _scaled_pipeline(KNeighborsRegressor(n_neighbors=7, weights="distance")),
        "Support Vector Machine": _scaled_pipeline(SVR(kernel="rbf", C=10.0, epsilon=0.1)),
    }


def build_classification_models() -> dict[str, Pipeline]:
    """Create classification models for buy / hold / sell prediction."""
    return {
        "Logistic Regression": _scaled_pipeline(LogisticRegression(max_iter=2000, class_weight="balanced")),
        "Random Forest Classifier": _tree_pipeline(
            RandomForestClassifier(
                n_estimators=250,
                max_depth=10,
                min_samples_leaf=2,
                class_weight="balanced",
                random_state=42,
                n_jobs=1,
            )
        ),
    }


def train_regression_suite(
    data: pd.DataFrame,
    feature_columns: list[str],
    target_column: str = "Target",
) -> dict[str, Any]:
    """Train and compare classical regression models."""
    split_index = _time_split(data)
    X_train = data.iloc[:split_index][feature_columns]
    X_test = data.iloc[split_index:][feature_columns]
    y_train = data.iloc[:split_index][target_column]
    y_test = data.iloc[split_index:][target_column]
    test_dates = data.iloc[split_index:]["Date"]

    fitted_models: dict[str, Pipeline] = {}
    predictions: dict[str, np.ndarray] = {}
    rows: list[dict[str, Any]] = []

    for model_name, model in build_regression_models().items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        metrics = regression_metrics(y_test, y_pred)

        fitted_models[model_name] = model
        predictions[model_name] = y_pred
        rows.append({"Model": model_name, **metrics})

    metrics_df = pd.DataFrame(rows).sort_values("RMSE").reset_index(drop=True)
    best_model_name = metrics_df.iloc[0]["Model"]

    return {
        "metrics": metrics_df,
        "fitted_models": fitted_models,
        "predictions": predictions,
        "best_model_name": best_model_name,
        "best_model": fitted_models[best_model_name],
        "best_predictions": predictions[best_model_name],
        "test_dates": test_dates,
        "y_test": y_test,
    }


def train_classification_suite(
    data: pd.DataFrame,
    feature_columns: list[str],
    label_column: str = "Signal",
) -> dict[str, Any]:
    """Train and compare buy / hold / sell classifiers."""
    if data[label_column].nunique() < 2:
        return {"metrics": pd.DataFrame(), "status": "Not enough class diversity for classification."}

    split_index = _time_split(data)
    X_train = data.iloc[:split_index][feature_columns]
    X_test = data.iloc[split_index:][feature_columns]
    y_train = data.iloc[:split_index][label_column]
    y_test = data.iloc[split_index:][label_column]

    fitted_models: dict[str, Pipeline] = {}
    predictions: dict[str, np.ndarray] = {}
    rows: list[dict[str, Any]] = []

    for model_name, model in build_classification_models().items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        metrics = classification_metrics(y_test, y_pred)

        fitted_models[model_name] = model
        predictions[model_name] = y_pred
        rows.append({"Model": model_name, **metrics})

    metrics_df = pd.DataFrame(rows).sort_values(["F1", "Accuracy"], ascending=False).reset_index(drop=True)
    best_model_name = metrics_df.iloc[0]["Model"]

    return {
        "metrics": metrics_df,
        "fitted_models": fitted_models,
        "predictions": predictions,
        "best_model_name": best_model_name,
        "best_model": fitted_models[best_model_name],
        "best_predictions": predictions[best_model_name],
        "y_test": y_test,
        "status": "ok",
    }


def predict_next_close(model: Pipeline, latest_feature_row: pd.DataFrame) -> float:
    """Predict the next-day close from the latest available features."""
    return float(model.predict(latest_feature_row)[0])


def predict_latest_signal(model: Pipeline, latest_feature_row: pd.DataFrame) -> str:
    """Predict the next trading decision label."""
    return str(model.predict(latest_feature_row)[0])


def recursive_regression_forecast(
    historical_data: pd.DataFrame,
    feature_columns: list[str],
    model: Pipeline,
    forecast_days: int = 7,
) -> pd.DataFrame:
    """Generate a recursive multi-step forecast using the best regression model."""
    future_base = historical_data[["Date", "Open", "High", "Low", "Close", "Volume"]].copy()
    forecast_rows: list[dict[str, Any]] = []

    for _ in range(forecast_days):
        engineered = add_technical_features(future_base)
        feature_frame = engineered[feature_columns].replace([np.inf, -np.inf], np.nan)
        feature_frame = feature_frame.ffill().bfill()
        latest_feature_row = feature_frame.tail(1)

        next_close = float(model.predict(latest_feature_row)[0])
        last_observation = future_base.iloc[-1]
        next_date = get_next_trading_day(last_observation["Date"])
        average_volume = float(future_base["Volume"].tail(10).mean())

        new_row = {
            "Date": next_date,
            "Open": float(last_observation["Close"]),
            "High": float(max(next_close, last_observation["Close"])),
            "Low": float(min(next_close, last_observation["Close"])),
            "Close": next_close,
            "Volume": average_volume,
        }
        forecast_rows.append({"Date": next_date, "Predicted_Close": next_close})
        future_base = pd.concat([future_base, pd.DataFrame([new_row])], ignore_index=True)

    return pd.DataFrame(forecast_rows)
