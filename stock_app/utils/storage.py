"""CSV storage helpers for prediction history and downloads."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
PREDICTION_HISTORY_PATH = BASE_DIR / "prediction_history.csv"


def append_prediction_history(record: dict[str, Any] | pd.DataFrame) -> None:
    """Append the current model snapshot to the project history CSV."""
    row_df = record.copy() if isinstance(record, pd.DataFrame) else pd.DataFrame([record])

    if PREDICTION_HISTORY_PATH.exists():
        previous = pd.read_csv(PREDICTION_HISTORY_PATH)
        combined = pd.concat([previous, row_df], ignore_index=True)
    else:
        combined = row_df

    combined.to_csv(PREDICTION_HISTORY_PATH, index=False)


def read_prediction_history() -> pd.DataFrame:
    """Load the saved history if it exists."""
    if not PREDICTION_HISTORY_PATH.exists():
        return pd.DataFrame()
    return pd.read_csv(PREDICTION_HISTORY_PATH)


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convert a dataframe into CSV bytes for Streamlit downloads."""
    return df.to_csv(index=False).encode("utf-8")
