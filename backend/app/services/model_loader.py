from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model as load_keras_model

FEATURE_COLUMNS = [
    "lag_1",
    "lag_7",
    "lag_14",
    "lag_30",
    "rolling_mean_7",
    "rolling_std_7",
    "rolling_mean_30",
    "rolling_std_30",
    "rsi_14",
    "day_of_week",
    "month",
]


def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gains = delta.clip(lower=0).rolling(period).mean()
    losses = -delta.clip(upper=0).rolling(period).mean()
    return 100 - (100 / (1 + gains / losses.replace(0, np.nan)))


def build_features(closes: pd.Series, forecast_date: pd.Timestamp) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "lag_1": closes.iloc[-1],
                "lag_7": closes.iloc[-7],
                "lag_14": closes.iloc[-14],
                "lag_30": closes.iloc[-30],
                "rolling_mean_7": closes.iloc[-7:].mean(),
                "rolling_std_7": closes.iloc[-7:].std(),
                "rolling_mean_30": closes.iloc[-30:].mean(),
                "rolling_std_30": closes.iloc[-30:].std(),
                "rsi_14": _rsi(closes).iloc[-1],
                "day_of_week": forecast_date.dayofweek,
                "month": forecast_date.month,
            }
        ],
        columns=FEATURE_COLUMNS,
    ).fillna(50.0)


class ModelLoader:
    def __init__(self, models_dir: Path):
        self.models_dir = models_dir
        self._cache: dict[str, Any] = {}

    def load(self, model_name: str) -> Any:
        if model_name in self._cache:
            return self._cache[model_name]
        paths = {
            "arima": self.models_dir / "arima_model.pkl",
            "xgboost": self.models_dir / "xgboost_model.pkl",
            "lstm": self.models_dir / "lstm_model.keras",
        }
        path = paths[model_name]
        if not path.exists():
            raise FileNotFoundError(f"Model file not found: {path}")
        model = load_keras_model(path) if model_name == "lstm" else joblib.load(path)
        self._cache[model_name] = model
        return model

    def forecast(
        self,
        model_name: str,
        prices: pd.DataFrame,
        horizon: int = 30,
    ) -> list[dict[str, float | date | str]]:
        model = self.load(model_name)
        closes = prices.set_index("date")["close"].astype(float).copy()
        future_dates = pd.bdate_range(pd.Timestamp(closes.index[-1]) + pd.Timedelta(days=1), periods=horizon)

        if model_name == "arima":
            prediction = model.get_forecast(steps=horizon)
            values = np.asarray(prediction.predicted_mean)
            intervals = np.asarray(prediction.conf_int(alpha=0.05))
            lower, upper = intervals[:, 0], intervals[:, 1]
        elif model_name == "xgboost":
            predictions = []
            for forecast_date in future_dates:
                value = float(model.predict(build_features(closes, forecast_date))[0])
                predictions.append(value)
                closes.loc[forecast_date.date()] = value
            values = np.asarray(predictions)
            spread = max(float(prices["close"].pct_change().std()) * 1.96, 0.02)
            lower, upper = values * (1 - spread), values * (1 + spread)
        else:
            scaler_path = self.models_dir / "lstm_scaler.pkl"
            if not scaler_path.exists():
                raise FileNotFoundError(f"LSTM scaler not found: {scaler_path}")
            scaler = joblib.load(scaler_path)
            sequence = scaler.transform(closes.to_numpy().reshape(-1, 1))[-60:].reshape(1, 60, 1)
            predictions = []
            for _ in range(horizon):
                scaled_value = float(model.predict(sequence, verbose=0)[0, 0])
                value = float(scaler.inverse_transform([[scaled_value]])[0, 0])
                predictions.append(value)
                sequence = np.concatenate(
                    [sequence[:, 1:, :], np.array(scaled_value).reshape(1, 1, 1)],
                    axis=1,
                )
            values = np.asarray(predictions)
            spread = max(float(prices["close"].pct_change().std()) * 1.96, 0.02)
            lower, upper = values * (1 - spread), values * (1 + spread)

        return [
            {
                "date": forecast_date.date(),
                "model_name": model_name,
                "predicted_price": round(float(value), 4),
                "lower_bound": round(float(low), 4),
                "upper_bound": round(float(high), 4),
            }
            for forecast_date, value, low, high in zip(future_dates, values, lower, upper)
        ]
