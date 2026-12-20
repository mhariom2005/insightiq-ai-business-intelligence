"""Run a small deterministic SQL safety/behavior benchmark against DuckDB."""
import json, time
from pathlib import Path
import pandas as pd
from insightiq.data.engine import DataEngine
from insightiq.sql.service import SQLExecutionService
from insightiq.sql.guard import SQLValidationError

ROOT = Path(__file__).resolve().parents[1]
frame = pd.read_csv(ROOT / "data" / "sample_sales.csv")
engine = DataEngine(); table = engine.register_frame("sales", frame)
cases = [
    {"name": "valid_aggregation", "sql": f'SELECT COUNT(*) AS n FROM "{table}"', "should_pass": True},
    {"name": "unknown_table", "sql": "SELECT * FROM payroll", "should_pass": False},
    {"name": "write_statement", "sql": f'DELETE FROM "{table}"', "should_pass": False},
    {"name": "multiple_statements", "sql": f'SELECT * FROM "{table}"; DROP TABLE "{table}"', "should_pass": False},
]
results=[]
for case in cases:
    started=time.perf_counter(); passed=False; error=None
    try:
        SQLExecutionService(engine).execute(case["sql"]); passed=True
    except Exception as exc: error=type(exc).__name__
    results.append({"name":case["name"],"expected_pass":case["should_pass"],"actual_pass":passed,
                    "correct":passed==case["should_pass"],"latency_ms":round((time.perf_counter()-started)*1000,2),"error":error})
report={"cases":results,"accuracy":sum(r["correct"] for r in results)/len(results)}
print(json.dumps(report,indent=2))
(ROOT/"artifacts").mkdir(exist_ok=True)
(ROOT/"artifacts"/"sql_safety_benchmark.json").write_text(json.dumps(report,indent=2))
