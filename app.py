from __future__ import annotations
import asyncio
import pandas as pd
import plotly.express as px
import streamlit as st
from insightiq.data.engine import DataEngine
from insightiq.analytics.quality import profile_dataframe
from insightiq.analytics.anomaly import detect_anomalies
from insightiq.analytics.forecasting import seasonal_naive_forecast
from insightiq.sql.service import SQLExecutionService
from insightiq.sql.generator import TextToSQLService
from insightiq.core.llm import OpenAICompatibleGateway

st.set_page_config(page_title="InsightIQ", page_icon="📊", layout="wide")
st.title("📊 InsightIQ")
st.caption("Autonomous-ready business intelligence · evidence before explanation")

if "engine" not in st.session_state: st.session_state.engine = None
if "frame" not in st.session_state: st.session_state.frame = None
if "table" not in st.session_state: st.session_state.table = None

with st.sidebar:
    st.header("Data workspace")
    uploaded = st.file_uploader("Upload a CSV dataset", type=["csv"])
    if uploaded and st.button("Load dataset", type="primary"):
        try:
            engine = DataEngine(); table, frame = engine.read_csv_bytes(uploaded.name, uploaded.getvalue())
            st.session_state.engine, st.session_state.table, st.session_state.frame = engine, table, frame
            st.success(f"Loaded {len(frame):,} rows into `{table}`")
        except Exception as exc: st.error(str(exc))
    st.caption("Demo mode uses deterministic local analytics. No paid API key is required.")

if st.session_state.frame is None:
    st.info("Upload a CSV to begin, or use the included sample dataset.")
    if st.button("Load sample sales dataset"):
        frame = pd.read_csv("data/sample_sales.csv")
        engine = DataEngine(); table = engine.register_frame("sample_sales", frame)
        st.session_state.engine, st.session_state.table, st.session_state.frame = engine, table, frame
        st.rerun()
else:
    frame, engine, table = st.session_state.frame, st.session_state.engine, st.session_state.table
    tabs = st.tabs(["Overview", "Ask with SQL", "Anomalies", "Forecasting", "Data quality"])
    with tabs[0]:
        p = profile_dataframe(frame)
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Rows", f"{p['rows']:,}"); c2.metric("Columns", p['columns_count'])
        c3.metric("Completeness", f"{p['completeness_pct']}%"); c4.metric("Duplicate rows", p['duplicate_rows'])
        st.subheader("Dataset preview"); st.dataframe(frame.head(100), use_container_width=True)
        numeric = frame.select_dtypes(include="number").columns.tolist()
        if numeric:
            col = st.selectbox("Explore numeric distribution", numeric)
            st.plotly_chart(px.histogram(frame, x=col, title=f"Distribution of {col}"), use_container_width=True)
    with tabs[1]:
        st.caption(f"Active analytical table: `{table}`. Queries are parsed and restricted to read-only SELECT statements.")
        gateway = OpenAICompatibleGateway()
        if gateway.configured:
            natural_question = st.text_input("Ask a business question", placeholder="Which regions have the highest total revenue?")
            if st.button("Generate SQL and analyze") and natural_question.strip():
                try:
                    result = asyncio.run(TextToSQLService(engine, gateway).generate_and_execute(natural_question))
                    st.success(f"Executed in {result['latency_ms']} ms · {result['row_count']} rows")
                    st.write(result.get("explanation", "")); st.code(result['sql'], language="sql")
                    st.dataframe(pd.DataFrame(result['rows']), use_container_width=True)
                except Exception as exc: st.error(str(exc))
        else:
            st.info("Natural-language SQL is available after configuring an OpenAI-compatible provider in .env. The raw SQL console works without an LLM.")
        question = st.text_area("SQL console", value=f'SELECT * FROM "{table}" LIMIT 20', height=110)
        if st.button("Validate and execute SQL"):
            try:
                result = SQLExecutionService(engine).execute(question)
                st.success(f"Executed in {result['latency_ms']} ms · {result['row_count']} rows")
                st.code(result['sql'], language="sql"); st.dataframe(pd.DataFrame(result['rows']), use_container_width=True)
            except Exception as exc: st.error(str(exc))
    with tabs[2]:
        numeric = frame.select_dtypes(include="number").columns.tolist()
        if numeric:
            col = st.selectbox("Metric to inspect", numeric, key="anomaly_col")
            method = st.selectbox("Detection method", ["iqr", "isolation_forest"])
            if st.button("Detect anomalies"):
                try:
                    out = detect_anomalies(frame, col, method)
                    flagged = out[out.anomaly]
                    st.metric("Flagged observations", len(flagged)); st.dataframe(flagged, use_container_width=True)
                except Exception as exc: st.error(str(exc))
        else: st.warning("No numeric columns found.")
    with tabs[3]:
        numeric = frame.select_dtypes(include="number").columns.tolist()
        if numeric:
            col = st.selectbox("Series", numeric, key="forecast_col")
            horizon = st.slider("Forecast horizon (observations)", 1, 24, 6)
            if st.button("Generate baseline forecast"):
                try:
                    forecast = seasonal_naive_forecast(frame[col], horizon=horizon)
                    st.dataframe(forecast, use_container_width=True)
                    st.caption("Baseline only: the repeated recent seasonal pattern is not a validated business forecast. Backtest before operational use.")
                    st.plotly_chart(px.line(forecast, x="step", y="forecast", title="Seasonal-naive baseline"), use_container_width=True)
                except Exception as exc: st.error(str(exc))
    with tabs[4]:
        p = profile_dataframe(frame)
        st.metric("Transparent quality score", f"{p['quality_score']} / 100")
        st.caption(p["score_note"])
        st.dataframe(pd.DataFrame(p["columns"]), use_container_width=True)
