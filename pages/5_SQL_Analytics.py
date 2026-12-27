"""Page 5: SQL Analytics (Mandatory 20 SQL Queries Runner)."""

from __future__ import annotations

import streamlit as st

from src.database import DBConfig, test_mysql_connection
from src.sql_queries import SQL_QUERIES, run_predefined_query
from src.ui_helpers import inject_custom_css
from src.visualizations import plot_sql_result_chart

st.set_page_config(page_title="SQL Analytics | Credit Risk Analysis", page_icon="🗄️", layout="wide")
inject_custom_css()

st.title("SQL Analytics (20 Mandatory Queries)")
st.caption("Execute all 20 analytical SQL queries directly against the `credit_risk_analysis.loan_data` database.")

cfg = DBConfig.from_env()
ok, status_msg = test_mysql_connection(cfg)
if ok:
    st.success(f"Database Engine: {status_msg} | Schema: `{cfg.database}`")
elif cfg.allow_sqlite_fallback:
    st.info("Running against local SQLite mirror (`ALLOW_SQLITE_FALLBACK=true`). Configure `.env` for MySQL 8.0.")
else:
    st.error(
        f"Database connection unavailable ({status_msg}). Configure `.env` and run `python -m src.database` to load MySQL."
    )

categories = ["All"] + list(dict.fromkeys(q["category"] for q in SQL_QUERIES))
sel_category = st.selectbox("Filter Queries by Category", categories)

filtered_queries = (
    SQL_QUERIES if sel_category == "All" else [q for q in SQL_QUERIES if q["category"] == sel_category]
)

query_options = {q["title"]: q["id"] for q in filtered_queries}
selected_title = st.selectbox("Select Analytical SQL Query", list(query_options.keys()))
selected_id = query_options[selected_title]
query_meta = next(q for q in SQL_QUERIES if q["id"] == selected_id)

c1, c2 = st.columns([1.2, 1])
with c1:
    st.markdown(f"**Category:** `{query_meta['category']}`")
    st.markdown(f"**Description:** {query_meta['description']}")
    st.markdown(f"**Business Interpretation:** {query_meta['business_interpretation']}")
with c2:
    st.code(query_meta["sql"], language="sql")

apply_limit = True
if query_meta.get("preview_limit"):
    apply_limit = st.checkbox(
        f"Apply UI preview limit ({query_meta['preview_limit']} rows) for faster rendering",
        value=True,
    )

try:
    result_df, backend = run_predefined_query(selected_id, config=cfg, apply_preview_limit=apply_limit)
    st.caption(f"Executed via **{backend.upper()}** | Returned **{len(result_df):,}** row(s)")

    chart = plot_sql_result_chart(result_df, query_meta.get("chart"))
    if chart is not None:
        st.plotly_chart(chart, use_container_width=True)

    st.dataframe(result_df, use_container_width=True, hide_index=True)

    csv_bytes = result_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=f"Download Query {selected_id} Results (CSV)",
        data=csv_bytes,
        file_name=f"sql_query_{selected_id:02d}_results.csv",
        mime="text/csv",
    )
except Exception as exc:
    st.error(f"Failed to execute SQL query: {exc}")
