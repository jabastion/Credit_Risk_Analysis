"""Page 2: Loan Product, Credit, Annuity & Down Payment Analysis."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.eda_analysis import (
    compute_bivariate_status_breakdown,
    compute_categorical_breakdown,
    compute_correlation_matrix,
    compute_numeric_summary,
)
from src.ui_helpers import (
    get_cleaned_dataframe,
    guard_empty_dataframe,
    inject_custom_css,
    render_sidebar_filters,
)
from src.visualizations import (
    BANKING_PALETTE,
    plot_box_by_status,
    plot_correlation_heatmap,
    plot_numeric_histogram,
)

st.set_page_config(page_title="Loan Analysis | Credit Risk Analysis", page_icon="💳", layout="wide")
inject_custom_css()

st.title("Loan & Financial Structure Analysis")
st.caption("Distribution of contract types, credit amounts, application amounts, annuities, and down payments.")

df = get_cleaned_dataframe()
filtered = render_sidebar_filters(df)
guard_empty_dataframe(filtered)

st.subheader("Contract Type Comparison")
ct_df = compute_bivariate_status_breakdown(filtered, "NAME_CONTRACT_TYPE")
col1, col2 = st.columns(2)
with col1:
    fig_ct = px.bar(
        ct_df,
        x="NAME_CONTRACT_TYPE",
        y="Total_Credit",
        color="NAME_CONTRACT_TYPE",
        text="Total_Credit",
        color_discrete_sequence=BANKING_PALETTE,
        title="Total Credit Amount by Contract Type",
    )
    fig_ct.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig_ct.update_layout(template="plotly_white", showlegend=False, height=380)
    st.plotly_chart(fig_ct, use_container_width=True)

with col2:
    fig_ann = px.bar(
        ct_df,
        x="NAME_CONTRACT_TYPE",
        y="Avg_Annuity",
        color="NAME_CONTRACT_TYPE",
        text="Avg_Annuity",
        color_discrete_sequence=BANKING_PALETTE,
        title="Average Annuity Payment by Contract Type",
    )
    fig_ann.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig_ann.update_layout(template="plotly_white", showlegend=False, height=380)
    st.plotly_chart(fig_ann, use_container_width=True)

st.divider()

st.subheader("Numerical Distributions & Status Comparisons")
d1, d2 = st.columns(2)
with d1:
    st.plotly_chart(
        plot_numeric_histogram(filtered, "AMT_CREDIT", "Granted Credit Amount (AMT_CREDIT)", color="#1e3a8a"),
        use_container_width=True,
    )
    st.plotly_chart(
        plot_numeric_histogram(filtered, "AMT_ANNUITY", "Periodic Annuity Amount (AMT_ANNUITY)", color="#0f766e"),
        use_container_width=True,
    )
with d2:
    st.plotly_chart(
        plot_numeric_histogram(filtered, "AMT_APPLICATION", "Requested Amount (AMT_APPLICATION)", color="#2563eb"),
        use_container_width=True,
    )
    st.plotly_chart(
        plot_numeric_histogram(filtered, "AMT_DOWN_PAYMENT", "Down Payment Amount (AMT_DOWN_PAYMENT)", color="#d97706"),
        use_container_width=True,
    )

b1, b2 = st.columns(2)
with b1:
    st.plotly_chart(
        plot_box_by_status(filtered, "AMT_CREDIT", "Credit Amount by Contract Status"),
        use_container_width=True,
    )
with b2:
    st.plotly_chart(
        plot_box_by_status(filtered, "AMT_ANNUITY", "Annuity Amount by Contract Status"),
        use_container_width=True,
    )

st.subheader("Top Product Combinations & Payment Types")
p1, p2 = st.columns(2)
with p1:
    prod_df = compute_categorical_breakdown(filtered, "PRODUCT_COMBINATION", top_n=10)
    st.dataframe(prod_df, use_container_width=True, hide_index=True)
with p2:
    pay_df = compute_categorical_breakdown(filtered, "NAME_PAYMENT_TYPE", top_n=10)
    st.dataframe(pay_df, use_container_width=True, hide_index=True)

st.subheader("Descriptive Statistics & Correlation Matrix")
st.dataframe(compute_numeric_summary(filtered), use_container_width=True, hide_index=True)
st.plotly_chart(plot_correlation_heatmap(compute_correlation_matrix(filtered)), use_container_width=True)
