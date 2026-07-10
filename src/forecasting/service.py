"""Comparable baseline and statistical healthcare demand forecasts."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.statespace.sarimax import SARIMAX

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class ForecastResult:
    """Forecast values and validation performance."""

    model: str
    forecast: pd.DataFrame
    metrics: dict[str, float]


class DemandForecaster:
    """Validate naive and SARIMA forecasts and select the lower-MAE model."""

    def forecast(self, frame: pd.DataFrame, date_column: str, value_column: str,
                 horizon: int = 30) -> ForecastResult:
        """Forecast daily demand with non-negative prediction intervals."""
        series = frame.set_index(date_column)[value_column].sort_index().asfreq("D", fill_value=0)
        if len(series) < 30:
            raise ValueError("At least 30 daily observations are required")
        validation_size = min(30, max(7, len(series) // 5))
        train, validation = series.iloc[:-validation_size], series.iloc[-validation_size:]
        naive = np.resize(train.iloc[-7:].to_numpy(), validation_size)
        candidates: list[tuple[str, np.ndarray]] = [("seasonal_naive", naive)]
        try:
            fitted = SARIMAX(train, order=(1, 1, 1), seasonal_order=(1, 0, 0, 7),
                             enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
            candidates.append(("sarima", np.asarray(fitted.forecast(validation_size))))
        except Exception:
            LOGGER.exception("SARIMA validation failed; using seasonal naive")
        best_name, best_values = min(
            candidates, key=lambda item: mean_absolute_error(validation, item[1])
        )
        mae = float(mean_absolute_error(validation, best_values))
        rmse = float(mean_squared_error(validation, best_values) ** .5)
        denominator = validation.replace(0, np.nan)
        mape = float(np.nanmean(np.abs((validation - best_values) / denominator)) * 100)
        future_index = pd.date_range(series.index.max() + pd.Timedelta(days=1),
                                     periods=horizon, freq="D")
        if best_name == "sarima":
            final = SARIMAX(series, order=(1, 1, 1), seasonal_order=(1, 0, 0, 7),
                            enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
            result = final.get_forecast(horizon)
            values = np.maximum(0, result.predicted_mean.to_numpy())
            intervals = result.conf_int()
            lower = np.maximum(0, intervals.iloc[:, 0].to_numpy())
            upper = np.maximum(values, intervals.iloc[:, 1].to_numpy())
        else:
            values = np.maximum(0, np.resize(series.iloc[-7:].to_numpy(), horizon))
            spread = max(float(series.iloc[-30:].std()), 1.0) * 1.96
            lower, upper = np.maximum(0, values - spread), values + spread
        forecast = pd.DataFrame({"date": future_index, "forecast": values,
                                 "lower_95": lower, "upper_95": upper})
        return ForecastResult(best_name, forecast, {"mae": mae, "rmse": rmse, "mape": mape})

