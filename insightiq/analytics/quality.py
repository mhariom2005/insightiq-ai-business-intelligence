import pandas as pd

def profile_dataframe(df: pd.DataFrame) -> dict:
    rows = len(df)
    missing_cells = int(df.isna().sum().sum())
    total_cells = int(rows * len(df.columns))
    duplicate_rows = int(df.duplicated().sum()) if rows else 0
    completeness = 100.0 if total_cells == 0 else 100 * (1 - missing_cells / total_cells)
    uniqueness = 100.0 if rows == 0 else 100 * (1 - duplicate_rows / rows)
    columns = []
    for name in df.columns:
        s = df[name]
        samples = s.dropna().astype(str).head(3).tolist()
        columns.append({"name": str(name), "dtype": str(s.dtype), "missing": int(s.isna().sum()),
                        "missing_pct": round(float(s.isna().mean() * 100), 2),
                        "distinct": int(s.nunique(dropna=True)), "samples": samples})
    return {"rows": rows, "columns_count": len(df.columns), "missing_cells": missing_cells,
            "duplicate_rows": duplicate_rows, "completeness_pct": round(completeness, 2),
            "uniqueness_pct": round(uniqueness, 2), "columns": columns,
            "quality_score": round((completeness + uniqueness) / 2, 2),
            "score_note": "Unweighted mean of cell completeness and row uniqueness; not a universal data-quality standard."}
