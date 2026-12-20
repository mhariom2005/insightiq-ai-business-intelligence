import pandas as pd
from sklearn.ensemble import IsolationForest

def detect_anomalies(df: pd.DataFrame, column: str, method: str = "iqr", contamination: float = 0.05) -> pd.DataFrame:
    if column not in df or not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError(f"{column!r} must be a numeric column")
    out = df.copy()
    values = pd.to_numeric(out[column], errors="coerce")
    if method == "iqr":
        q1, q3 = values.quantile([0.25, 0.75]); iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        out["anomaly"] = (values < lower) | (values > upper)
        out["anomaly_score"] = ((values - values.median()).abs() / (iqr if iqr else 1)).fillna(0)
        out.attrs["thresholds"] = {"lower": float(lower), "upper": float(upper)}
    elif method == "isolation_forest":
        valid = values.notna()
        out["anomaly"] = False; out["anomaly_score"] = 0.0
        if valid.sum() < 10:
            raise ValueError("Isolation Forest requires at least 10 non-null observations")
        model = IsolationForest(contamination=contamination, random_state=42)
        pred = model.fit_predict(values[valid].to_frame())
        scores = -model.decision_function(values[valid].to_frame())
        out.loc[valid, "anomaly"] = pred == -1
        out.loc[valid, "anomaly_score"] = scores
    else:
        raise ValueError("method must be 'iqr' or 'isolation_forest'")
    return out
