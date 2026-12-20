import pandas as pd
from insightiq.analytics.anomaly import detect_anomalies
from insightiq.analytics.forecasting import seasonal_naive_forecast, evaluate_forecast

def test_iqr_flags_extreme_value():
    out = detect_anomalies(pd.DataFrame({"revenue": [10, 11, 9, 10, 12, 500]}), "revenue")
    assert bool(out.iloc[-1]["anomaly"])

def test_seasonal_naive_horizon():
    result = seasonal_naive_forecast(pd.Series([1,2,3,4,5,6]), horizon=3, season_length=2)
    assert result["forecast"].tolist() == [5.0, 6.0, 5.0]

def test_forecast_metrics():
    metrics = evaluate_forecast(pd.Series([10, 20]), pd.Series([12, 18]))
    assert metrics["mae"] == 2
    assert metrics["rmse"] == 2
