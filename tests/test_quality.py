import pandas as pd
from insightiq.analytics.quality import profile_dataframe

def test_profile_reports_missing_and_duplicates():
    df = pd.DataFrame({"a": [1, 1, None], "b": ["x", "x", "z"]})
    p = profile_dataframe(df)
    assert p["rows"] == 3
    assert p["missing_cells"] == 1
    assert p["duplicate_rows"] == 1
    assert 0 <= p["quality_score"] <= 100
