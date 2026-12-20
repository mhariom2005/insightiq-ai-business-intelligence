# Engineering roadmap and acceptance criteria

## Milestone 1 — Foundation (implemented in this repository)
- [x] Modular Python package.
- [x] DuckDB CSV ingestion.
- [x] SQLGlot read-only SELECT validation and table allowlist.
- [x] Transparent data quality profiling.
- [x] IQR / Isolation Forest anomaly utilities.
- [x] Seasonal-naive forecast and error metrics.
- [x] FastAPI and Streamlit interfaces.
- [x] Basic tests and CI workflow.

## Milestone 2 — Data engineering
- [ ] Pydantic dataset contracts and schema drift detection.
- [ ] CSV / XLSX / JSON ingestion with size and type checks.
- [ ] Reusable cleaning and transformation plans.
- [ ] Dataset version metadata and lineage records.
- [ ] Tests for malformed files, encoding, null-heavy data, and schema changes.

## Milestone 3 — Text-to-SQL
- [ ] Provider gateway integration with model capability checks.
- [ ] Schema and business glossary context construction.
- [ ] SQL generation with structured output schema.
- [ ] AST validation, execution, repair loop, and query explanation.
- [ ] Benchmark set with gold queries and result-level checks.

## Milestone 4 — Semantic RAG
- [ ] Local sentence-transformer embeddings.
- [ ] FAISS index and metadata persistence.
- [ ] Document chunking and source citations.
- [ ] Retrieval benchmark: Recall@K, Precision@K, MRR.
- [ ] Prompt-injection isolation for retrieved content.

## Milestone 5 — Agent orchestration
- [ ] LangGraph state graph with typed state.
- [ ] Explicit tool contracts and permission boundaries.
- [ ] Conditional routing, retries, and bounded execution.
- [ ] Run trace, latency, errors, and evidence capture.
- [ ] Human approval before consequential external actions.

## Milestone 6 — Decision intelligence
- [ ] KPI catalog and metric definitions.
- [ ] Chronological forecasting backtests and model comparison.
- [ ] Anomaly labeling/evaluation workflow.
- [ ] RFM segmentation and cluster interpretation.
- [ ] Evidence-backed insight and report generation.

## Milestone 7 — Production-style delivery
- [ ] Persistent sessions and database migrations.
- [ ] Authentication / authorization for multi-user deployment.
- [ ] Observability and privacy-aware logs.
- [ ] End-to-end tests and load/resource tests.
- [ ] Deployment health checks, demo mode, and documentation.
