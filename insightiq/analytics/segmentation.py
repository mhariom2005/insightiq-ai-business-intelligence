import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

def segment_customers(df: pd.DataFrame, feature_columns: list[str], clusters: int = 3) -> tuple[pd.DataFrame, dict]:
    if len(feature_columns) < 2 or any(c not in df for c in feature_columns):
        raise ValueError("Provide at least two existing numeric feature columns")
    X = df[feature_columns].apply(pd.to_numeric, errors="coerce")
    valid = X.dropna()
    if len(valid) <= clusters or clusters < 2:
        raise ValueError("Need more complete rows than clusters; clusters must be >= 2")
    scaled = StandardScaler().fit_transform(valid)
    model = KMeans(n_clusters=clusters, random_state=42, n_init="auto")
    labels = model.fit_predict(scaled)
    result = df.loc[valid.index].copy(); result["segment"] = labels
    score = float(silhouette_score(scaled, labels)) if len(set(labels)) > 1 else None
    return result, {"clusters": clusters, "silhouette_score": score, "rows_clustered": len(result),
                    "features": feature_columns}
