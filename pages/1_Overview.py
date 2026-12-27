"""Page 1: Portfolio Overview & Data Health."""

from __future__ import annotations

import streamlit as st

from src.eda_analysis import (
    compute_bivariate_status_breakdown,
    compute_missing_summary,
    compute_overview_kpis,
)
from src.ui_helpers import (
    format_currency,
    get_cleaned_dataframe,
    guard_empty_dataframe,
    inject_custom_css,
    render_scope_notice,
    render_sidebar_filters,
)
from src.visualizations import plot_status_by_category, plot_status_distribution

st.set_page_config(page_title="Overview | Credit Risk Analysis", page_icon="📊", layout="wide")
inject_custom_css()

st.title("Portfolio Overview")
st.caption("High-level summary of loan applications, credit volume, contract statuses, and approval conversion.")
render_scope_notice()

df = get_cleaned_dataframe()
filtered = render_sidebar_filters(df)
guard_empty_dataframe(filtered)

kpis = compute_overview_kpis(filtered)

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Applications", f"{kpis['total_applications']:,}")
c2.metric("Total Credit Amount", format_currency(kpis["total_credit_amount"]))
c3.metric("Avg Credit Amount", format_currency(kpis["avg_credit_amount"]))
c4.metric("Total App Amount", format_currency(kpis["total_application_amount"]))
c5.metric("Approval %", f"{kpis['approval_rate_pct']:.2f}%")
c6.metric("Refusal %", f"{kpis['refusal_rate_pct']:.2f}%")

st.divider()

col_left, col_right = st.columns(2)
with col_left:
    st.plotly_chart(plot_status_distribution(filtered), use_container_width=True)
with col_right:
    st.plotly_chart(
        plot_status_by_category(
            filtered, "NAME_CONTRACT_TYPE", "Application Status by Contract Type", top_n=10
        ),
        use_container_width=True,
    )

st.subheader("Contract Status Breakdown Table")
status_table = compute_bivariate_status_breakdown(filtered, "NAME_CONTRACT_TYPE")
st.dataframe(status_table, use_container_width=True, hide_index=True)

with st.expander("Missing Value Audit (Cleaned Dataset)"):
    missing_df = compute_missing_summary(filtered)
    st.dataframe(missing_df, use_container_width=True, hide_index=True)
