"""Credit Risk Analysis Dashboard - Main Entry Point."""

from __future__ import annotations

import streamlit as st

from src.database import DBConfig, test_mysql_connection
from src.eda_analysis import compute_overview_kpis
from src.ui_helpers import (
    format_currency,
    get_cleaned_dataframe,
    inject_custom_css,
    render_scope_notice,
)

st.set_page_config(
    page_title="Credit Risk Analysis Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

st.title("Credit Risk Analysis Dashboard")
st.caption(
    "Credit Risk Analysis & Loan Application Behaviour Using Exploratory Data Analysis (EDA) & SQL"
)

render_scope_notice()

df = get_cleaned_dataframe()
kpis = compute_overview_kpis(df)

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Cleaned Applications", f"{kpis['total_applications']:,}")
col2.metric("Unique Customers", f"{kpis['unique_customers']:,}")
col3.metric("Total Credit Offered", format_currency(kpis["total_credit_amount"]))
col4.metric("Average Credit Amount", format_currency(kpis["avg_credit_amount"]))
col5.metric("Approval Rate", f"{kpis['approval_rate_pct']:.2f}%")

st.divider()

left, right = st.columns([1.3, 1])

with left:
    st.subheader("Dashboard Navigation Guide")
    st.markdown(
        """
        Use the sidebar page selector to explore each analytical module:

        1. **Overview**: Portfolio KPIs, contract status mix, approval percentages, and missing-value audit.
        2. **Loan Analysis**: Contract types, credit vs. requested application amounts, annuity burden, and down payments.
        3. **Customer Analysis**: Client types (Repeater, New, Refreshed), repeat-application cohorts, accompanying suite, and channel patterns.
        4. **Credit Risk Analysis**: Application-level risk indicators, rejection reason breakdown, yield pricing risk, and high-risk segments.
        5. **SQL Analytics**: Interactive runner for all **20 mandatory SQL queries** against the MySQL `credit_risk_analysis` database.
        6. **Insights & Reports**: Key data-driven findings, lending recommendations, and downloadable filtered CSV exports.
        """
    )

with right:
    st.subheader("System & Database Status")
    cfg = DBConfig.from_env()
    ok, msg = test_mysql_connection(cfg)
    if ok:
        st.success(f"MySQL Connected: {msg}")
    else:
        st.warning(f"MySQL Status: {msg}")
        if cfg.allow_sqlite_fallback:
            st.info("Local SQLite fallback is enabled (`ALLOW_SQLITE_FALLBACK=true`) for offline SQL execution.")

    st.info(
        f"**Dataset Schema**: {df.shape[0]:,} rows x 36 source columns "
        "(merged from `Loan_data_1st_half.csv` and `Loan_data_2nd_half.json`, "
        "104 exact duplicates removed, sentinel `365243` normalized to NULL)."
    )

st.subheader("Cleaned Dataset Preview (First 10 Records)")
st.dataframe(df.head(10), use_container_width=True)
