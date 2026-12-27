"""Page 3: Customer Segments, Repeat Borrowers & Channel Demographics."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.credit_risk_analysis import (
    analyze_repeat_client_history,
    summarize_demographic_availability,
)
from src.eda_analysis import (
    compute_application_timing,
    compute_bivariate_status_breakdown,
)
from src.ui_helpers import (
    get_cleaned_dataframe,
    guard_empty_dataframe,
    inject_custom_css,
    render_sidebar_filters,
)
from src.visualizations import BANKING_PALETTE, plot_status_by_category

st.set_page_config(page_title="Customer Analysis | Credit Risk Analysis", page_icon="👥", layout="wide")
inject_custom_css()

st.title("Customer & Channel Analysis")
st.caption("Client type breakdown, repeat-applicant behavior, accompanying suite, and processing channels.")

df = get_cleaned_dataframe()
filtered = render_sidebar_filters(df)
guard_empty_dataframe(filtered)

demo_info = summarize_demographic_availability(filtered)
if not demo_info["has_income_data"] or not demo_info["has_age_data"]:
    st.info(
        "Applicant income and age columns are not included in this 36-column application dataset. "
        "Customer analysis below uses all available customer attributes: `NAME_CLIENT_TYPE`, "
        "`NAME_TYPE_SUITE`, `CHANNEL_TYPE`, `NAME_SELLER_INDUSTRY`, and repeat application history per `SK_ID_CURR`."
    )

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(
        plot_status_by_category(filtered, "NAME_CLIENT_TYPE", "Application Status by Client Type", top_n=10),
        use_container_width=True,
    )
with col2:
    st.plotly_chart(
        plot_status_by_category(filtered, "NAME_TYPE_SUITE", "Application Status by Accompanying Suite", top_n=10),
        use_container_width=True,
    )

st.subheader("Client Type Performance Summary")
client_df = compute_bivariate_status_breakdown(filtered, "NAME_CLIENT_TYPE")
st.dataframe(client_df, use_container_width=True, hide_index=True)

st.subheader("Repeat Customer Frequency Analysis (Grouped by SK_ID_CURR)")
repeat_df = analyze_repeat_client_history(filtered)
r1, r2 = st.columns([1.1, 1])
with r1:
    st.dataframe(repeat_df, use_container_width=True, hide_index=True)
with r2:
    fig_rep = px.bar(
        repeat_df,
        x="app_bucket",
        y="Approval_Rate_%",
        text="Approval_Rate_%",
        color="app_bucket",
        color_discrete_sequence=BANKING_PALETTE,
        title="Approval Rate (%) by Customer Application Frequency",
    )
    fig_rep.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_rep.update_layout(template="plotly_white", showlegend=False, height=360)
    st.plotly_chart(fig_rep, use_container_width=True)

st.subheader("Distribution Channel & Application Timing")
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(
        plot_status_by_category(filtered, "CHANNEL_TYPE", "Applications by Channel Type", top_n=10),
        use_container_width=True,
    )
with c2:
    by_day, by_hour = compute_application_timing(filtered)
    fig_hr = px.line(
        by_hour,
        x="HOUR_APPR_PROCESS_START",
        y="Total",
        markers=True,
        title="Application Volume by Hour of Day",
    )
    fig_hr.update_layout(template="plotly_white", height=400)
    st.plotly_chart(fig_hr, use_container_width=True)
