from __future__ import annotations
import uuid
import json
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field
from insightiq.core.config import settings
from insightiq.data.engine import DataEngine
from insightiq.analytics.quality import profile_dataframe
from insightiq.analytics.anomaly import detect_anomalies
from insightiq.sql.service import SQLExecutionService
from insightiq.sql.generator import TextToSQLService
from insightiq.core.llm import LLMUnavailable

app = FastAPI(title=settings.app_name, version="0.2.0", description="Evidence-backed business intelligence API")
_sessions: dict[str, tuple[DataEngine, str, object]] = {}

class QueryRequest(BaseModel):
    session_id: str
    sql: str = Field(min_length=1, max_length=20000)

class NaturalLanguageRequest(BaseModel):
    session_id: str
    question: str = Field(min_length=3, max_length=2000)

class AnomalyRequest(BaseModel):
    session_id: str
    column: str
    method: str = "iqr"

@app.get("/health")
def health(): return {"status": "ok", "service": settings.app_name, "version": "0.2.0"}

@app.post("/v1/datasets/upload")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Only CSV uploads are supported in this API version")
    content = await file.read()
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"Upload exceeds {settings.max_upload_mb} MB limit")
    engine = DataEngine()
    try:
        table, frame = engine.read_csv_bytes(file.filename, content)
    except Exception as exc:
        engine.close(); raise HTTPException(400, f"Could not ingest CSV: {exc}") from exc
    sid = str(uuid.uuid4())
    _sessions[sid] = (engine, table, frame)
    return {"session_id": sid, "table": table, "rows": len(frame), "columns": list(frame.columns),
            "profile": profile_dataframe(frame)}

@app.post("/v1/sql/execute")
def execute_sql(req: QueryRequest):
    if req.session_id not in _sessions: raise HTTPException(404, "Unknown or expired dataset session")
    engine, _, _ = _sessions[req.session_id]
    try: return SQLExecutionService(engine).execute(req.sql)
    except ValueError as exc: raise HTTPException(400, str(exc)) from exc
    except Exception as exc: raise HTTPException(400, f"Query execution failed: {exc}") from exc

@app.post("/v1/sql/ask")
async def ask_sql(req: NaturalLanguageRequest):
    if req.session_id not in _sessions: raise HTTPException(404, "Unknown or expired dataset session")
    engine, _, _ = _sessions[req.session_id]
    try: return await TextToSQLService(engine).generate_and_execute(req.question)
    except LLMUnavailable as exc: raise HTTPException(503, str(exc)) from exc
    except ValueError as exc: raise HTTPException(400, str(exc)) from exc

@app.post("/v1/analytics/anomalies")
def anomalies(req: AnomalyRequest):
    if req.session_id not in _sessions: raise HTTPException(404, "Unknown or expired dataset session")
    _, _, frame = _sessions[req.session_id]
    try:
        result = detect_anomalies(frame, req.column, req.method)
        flagged = result[result.anomaly]
        return {"method": req.method, "column": req.column, "anomaly_count": len(flagged),
                "rows": json.loads(flagged.head(200).to_json(orient="records", date_format="iso")), "total_rows": len(frame)}
    except ValueError as exc: raise HTTPException(400, str(exc)) from exc
