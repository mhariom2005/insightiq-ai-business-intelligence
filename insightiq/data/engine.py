from __future__ import annotations
import re
from pathlib import Path
import duckdb
import pandas as pd

class DataEngine:
    """Per-session DuckDB engine. Uploaded data is held in memory by default."""
    def __init__(self):
        self.con = duckdb.connect(database=":memory:")
        self.tables: set[str] = set()

    @staticmethod
    def normalize_table_name(name: str) -> str:
        name = re.sub(r"[^a-zA-Z0-9_]", "_", Path(name).stem.lower())
        if not name or name[0].isdigit():
            name = f"dataset_{name}"
        return name[:60]

    def register_frame(self, name: str, frame: pd.DataFrame) -> str:
        if frame.empty:
            raise ValueError("The uploaded dataset contains no rows.")
        table = self.normalize_table_name(name)
        # DuckDB registers the frame by reference; CREATE TABLE materializes it.
        self.con.register("_incoming_frame", frame)
        try:
            self.con.execute(f'CREATE OR REPLACE TABLE "{table}" AS SELECT * FROM _incoming_frame')
        finally:
            self.con.unregister("_incoming_frame")
        self.tables.add(table)
        return table

    def read_csv_bytes(self, filename: str, content: bytes) -> tuple[str, pd.DataFrame]:
        from io import BytesIO
        frame = pd.read_csv(BytesIO(content))
        table = self.register_frame(filename, frame)
        return table, frame

    def query(self, sql: str) -> pd.DataFrame:
        return self.con.execute(sql).fetchdf()

    def schema(self, table: str) -> list[dict]:
        if table not in self.tables:
            raise ValueError("Unknown table")
        rows = self.con.execute(f'DESCRIBE "{table}"').fetchall()
        return [{"column": r[0], "type": r[1], "nullable": r[2]} for r in rows]

    def close(self):
        self.con.close()
