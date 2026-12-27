"""Page 4: Application-Level Credit Risk Indicators & High-Risk Segments."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.credit_risk_analysis import analyze_reject_reasons, analyze_segment_risk
from src.ui_helpers import (
    get_cleaned_dataframe,
    guard_empty_dataframe,
    inject_custom_css,
    render_scope_notice,
    render_sidebar_filters,
)
from src.visualizations import BANKING_PALETTE, plot_segment_risk_bar

st.set_page_config(page_title="Credit Risk Analysis | Credit Risk Analysis", page_icon="⚠️", layout="wide")
inject_custom_css()

st.title("Credit Risk Indicator Analysis")
st.caption("Identifying higher-risk application segments, rejection drivers, yield pricing tiers, and credit expansion ratios.")
render_scope_notice()

df = get_cleaned_dataframe()
filtered = render_sidebar_filters(df)
guard_empty_dataframe(filtered)

# Top Risk KPIs
high_risk_share = round((filtered["RISK_TIER"] == "High Risk Indicator").mean() * 100, 2)
elevated_share = round((filtered["RISK_TIER"] == "Elevated Risk Indicator").mean() * 100, 2)
high_yield_share = round((filtered["NAME_YIELD_GROUP"] == "high").mean() * 100, 2)
high_credit_cnt = int((filtered["AMT_CREDIT"] > 500_000).sum())
avg_risk_score = round(float(filtered["RISK_INDICATOR_SCORE"].mean()), 2)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Mean Risk Indicator Score", f"{avg_risk_score} / 100")
k2.metric("High Risk Tier Share", f"{high_risk_share:.2f}%")
k3.metric("Elevated Risk Tier Share", f"{elevated_share:.2f}%")
k4.metric("High-Yield Group Share", f"{high_yield_share:.2f}%")
k5.metric("Large Credit (>500K)", f"{high_credit_cnt:,}")

st.divider()

col1, col2 = st.columns(2)
with col1:
    tier_counts = filtered["RISK_TIER"].value_counts().reset_index()
    tier_counts.columns = ["Risk_Tier", "Applications"]
    fig_tier = px.bar(
        tier_counts,
        x="Risk_Tier",
        y="Applications",
        color="Risk_Tier",
        text="Applications",
        color_discrete_sequence=["#16a34a", "#f59e0b", "#ea580c", "#dc2626"],
        title="Application Distribution Across Risk Indicator Tiers",
    )
    fig_tier.update_traces(texttemplate="%{text:,}", textposition="outside")
    fig_tier.update_layout(template="plotly_white", showlegend=False, height=390)
    st.plotly_chart(fig_tier, use_container_width=True)

with col2:
    reject_df = analyze_reject_reasons(filtered)
    if not reject_df.empty:
        fig_rej = px.bar(
            reject_df,
            x="CODE_REJECT_REASON",
            y="Refused_Count",
            text="Share_of_Refusals_%",
            color="CODE_REJECT_REASON",
            color_discrete_sequence=BANKING_PALETTE,
            title="Refused Applications by Rejection Reason Code",
        )
        fig_rej.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_rej.update_layout(template="plotly_white", showlegend=False, height=390)
        st.plotly_chart(fig_rej, use_container_width=True)
    else:
        st.info("No 'Refused' applications in the current filtered subset.")

st.subheader("Segment Risk Comparison")
segment_choice = st.selectbox(
    "Select Segment Dimension to Evaluate Risk Indicators:",
    options=[
        "NAME_YIELD_GROUP",
        "NAME_SELLER_INDUSTRY",
        "NAME_PRODUCT_TYPE",
        "NAME_CONTRACT_TYPE",
        "NAME_CLIENT_TYPE",
        "CHANNEL_TYPE",
        "CREDIT_TIER",
    ],
)

seg_df = analyze_segment_risk(filtered, segment_choice, min_count=5)
s1, s2 = st.columns(2)
with s1:
    st.plotly_chart(
        plot_segment_risk_bar(
            seg_df,
            segment_col=segment_choice,
            metric_col="Refusal_Rate_%",
            title=f"Refusal Rate (%) by {segment_choice}",
        ),
        use_container_width=True,
    )
with s2:
    st.plotly_chart(
        plot_segment_risk_bar(
            seg_df,
            segment_col=segment_choice,
            metric_col="Avg_Risk_Score",
            title=f"Average Risk Indicator Score by {segment_choice}",
        ),
        use_container_width=True,
    )

st.dataframe(seg_df, use_container_width=True, hide_index=True)

if not reject_df.empty:
    with st.expander("Rejection Reason Code Details"):
        st.dataframe(reject_df, use_container_width=True, hide_index=True)
