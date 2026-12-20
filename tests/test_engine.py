import pandas as pd
from insightiq.data.engine import DataEngine

def test_ingest_and_query():
    engine = DataEngine()
    table = engine.register_frame("Sales 2026.csv", pd.DataFrame({"revenue": [10, 20]}))
    assert table == "sales_2026"
    assert engine.query(f'SELECT SUM(revenue) AS total FROM "{table}"').iloc[0]["total"] == 30
