from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

def seasonal_naive_forecast(series: pd.Series, horizon: int = 6, season_length: int = 12) -> pd.DataFrame:
    y = pd.to_numeric(series, errors="coerce").dropna().astype(float)
    if len(y) < 3 or horizon < 1:
        raise ValueError("Provide at least 3 observations and a positive horizon")
    season = y.iloc[-min(season_length, len(y)):].to_numpy()
    preds = np.resize(season, horizon)
    return pd.DataFrame({"step": np.arange(1, horizon + 1), "forecast": preds,
                         "lower_approx": preds - 1.96 * y.std(ddof=1),
                         "upper_approx": preds + 1.96 * y.std(ddof=1)})

def evaluate_forecast(actual: pd.Series, predicted: pd.Series) -> dict:
    pair = pd.concat([actual, predicted], axis=1).dropna()
    if pair.empty: raise ValueError("No overlapping actual/predicted observations")
    a, p = pair.iloc[:, 0].astype(float), pair.iloc[:, 1].astype(float)
    denom = a.abs().replace(0, np.nan)
    smape = (200 * (a - p).abs() / (a.abs() + p.abs()).replace(0, np.nan)).mean()
    return {"n": len(pair), "mae": float(mean_absolute_error(a, p)),
            "rmse": float(mean_squared_error(a, p) ** 0.5),
            "smape_pct": None if pd.isna(smape) else float(smape),
            "bias": float((p - a).mean())}
