# InsightIQ — Evidence-Backed Business Intelligence

InsightIQ is an open-source portfolio project for exploring business datasets with safe SQL, transparent data-quality profiling, anomaly detection, baseline forecasting, and an API-backed architecture. The goal is to make analytical work inspectable: show the query, calculation, evidence, and limitations rather than returning unsupported AI-generated claims.

> **Project status:** engineering foundation / active build. This repository does not yet claim a production-grade autonomous multi-agent system. The current working capabilities and planned capabilities are distinguished below.

## Current working capabilities

- CSV ingestion into an in-memory DuckDB session.
- Dataset profiling: missingness, duplicates, distinct values, completeness, uniqueness, and a documented composite score.
- SQL AST validation with SQLGlot: one read-only SELECT statement, known-table checks, and row caps.
- SQL execution with result preview and latency measurement.
- Optional schema-grounded natural-language-to-SQL generation through an OpenAI-compatible model gateway, followed by the same mandatory AST validation.
- IQR and Isolation Forest anomaly detection.
- Seasonal-naive forecasting baseline and MAE/RMSE/sMAPE/bias evaluation utilities.
- K-means customer segmentation utility with silhouette score.
- FastAPI endpoints for health, upload, safe SQL execution, and anomaly detection.
- Streamlit dashboard for the core workflow.
- Transparent TF-IDF lexical knowledge retrieval baseline. This is **not** embedding-based semantic RAG.
- Optional OpenAI-compatible LLM gateway for natural-language SQL generation. Core deterministic demo functions do not require an API key.
- Pytest suite and a small SQL safety benchmark.

## Architecture

```text
Streamlit UI  ───────────────┐
                             v
                         FastAPI API
                             |
           ┌─────────────────┼──────────────────┐
           v                 v                  v
      Data services      SQL service       ML analytics
           |                 |                  |
           v                 v                  v
        DuckDB          SQLGlot guard     sklearn / pandas
           |
           v
    Uploaded datasets

Optional integrations: OpenAI-compatible inference gateway; TF-IDF retrieval baseline.
```

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

Choose **Load sample sales dataset** or upload a CSV. No API key is required for the deterministic analytics demo.

## Run the API

```bash
uvicorn insightiq.api.main:app --reload
```

Open `/docs` for interactive API documentation. Upload a CSV to `POST /v1/datasets/upload`, then use its `session_id` with `/v1/sql/execute` or `/v1/analytics/anomalies`.

## Run tests and benchmark

```bash
pytest -q
python scripts/evaluate_sql.py
```

The benchmark writes `artifacts/sql_safety_benchmark.json`. It is a small regression benchmark, not a statistically meaningful model benchmark.

## Optional model gateway

Set `LLM_BASE_URL`, `LLM_MODEL`, and optionally `LLM_API_KEY` in `.env` for an OpenAI-compatible `/chat/completions` endpoint. For example, a compatible hosted inference provider or local gateway can be configured. Check the selected provider's current free-tier terms, model availability, rate limits, and data policy before use. No provider is assumed to be permanently free.

## Optional semantic RAG dependencies

`requirements-rag.txt` is reserved for the next semantic retrieval milestone. The current retriever is explicitly a TF-IDF lexical baseline; do not present it as dense-vector RAG.

## Security notes and limitations

- SQLGlot AST validation is a defense-in-depth control, not a complete sandbox. Keep DuckDB connections isolated, use read-only database credentials for external databases, and enforce process/container CPU, memory, and wall-clock limits in deployment.
- The API currently stores dataset sessions in process memory. Sessions are lost on restart and are not suitable for multi-worker production deployment.
- CSV is the only upload format implemented in this milestone.
- The current forecasting function is a baseline, not a validated business forecasting model. Backtesting and chronological evaluation are required before business use.
- Anomaly flags are candidate observations, not proof of fraud or root cause.
- Natural-language SQL generation is available when a compatible provider is configured. Stateful multi-agent orchestration is not yet implemented; the current workflow module is a deterministic foundation.
- Never upload confidential business data to a third-party model provider without authorization.

## Roadmap

1. Foundation, API, SQL safety, profiling, baseline ML (current milestone).
2. Robust data contracts, validation, lineage, and multi-format ingestion.
3. Expand Text-to-SQL with business glossary retrieval, repair workflows, and result-level benchmark evaluation.
4. Semantic RAG with local embeddings, FAISS, metadata, citations, and retrieval evaluation.
5. Stateful LangGraph orchestration with typed tools, traces, retries, and human approval.
6. Forecast backtesting, segmentation evaluation, KPI definitions, and evidence-backed insight generation.
7. Executive reporting, observability, persistence, deployment hardening, and end-to-end tests.

## Contribution and interview honesty

This is a portfolio engineering project, not a claim of production customer deployment. Add measured benchmark results only after running the scripts. Document design decisions, trade-offs, test evidence, and known limitations as implementation progresses.
