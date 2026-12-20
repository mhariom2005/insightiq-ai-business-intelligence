from __future__ import annotations
import time
import json
from insightiq.sql.guard import SQLGuard
from insightiq.core.config import settings

class SQLExecutionService:
    def __init__(self, engine):
        self.engine = engine

    def execute(self, sql: str) -> dict:
        guard = SQLGuard(self.engine.tables, settings.max_sql_rows)
        safe_sql = guard.validate(sql)
        started = time.perf_counter()
        # DuckDB's progress handler is not exposed consistently across versions;
        # deployment should additionally enforce process/container resource limits.
        result = self.engine.query(safe_sql)
        elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
        return {"sql": safe_sql, "rows": json.loads(result.to_json(orient="records", date_format="iso")),
                "columns": list(result.columns), "row_count": len(result), "latency_ms": elapsed_ms}
