"""Page 6: Key Insights, Business Recommendations & Data Exports."""

from __future__ import annotations

import streamlit as st

from src.credit_risk_analysis import analyze_reject_reasons, analyze_segment_risk
from src.eda_analysis import compute_overview_kpis
from src.ui_helpers import (
    format_currency,
    get_cleaned_dataframe,
    guard_empty_dataframe,
    inject_custom_css,
    render_scope_notice,
    render_sidebar_filters,
)

st.set_page_config(page_title="Insights & Reports | Credit Risk Analysis", page_icon="📑", layout="wide")
inject_custom_css()

st.title("Insights, Recommendations & Exports")
st.caption("Executive takeaways computed dynamically from the active portfolio slice, plus CSV export.")
render_scope_notice()

df = get_cleaned_dataframe()
filtered = render_sidebar_filters(df)
guard_empty_dataframe(filtered)

kpis = compute_overview_kpis(filtered)
contract_risk = analyze_segment_risk(filtered, "NAME_CONTRACT_TYPE", min_count=1)
yield_risk = analyze_segment_risk(filtered, "NAME_YIELD_GROUP", min_count=1)
client_risk = analyze_segment_risk(filtered, "NAME_CLIENT_TYPE", min_count=1)
reject_df = analyze_reject_reasons(filtered)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Filtered Applications", f"{kpis['total_applications']:,}")
c2.metric("Approval Rate", f"{kpis['approval_rate_pct']:.2f}%")
c3.metric("Refusal Rate", f"{kpis['refusal_rate_pct']:.2f}%")
c4.metric("Total Credit Volume", format_currency(kpis["total_credit_amount"]))

st.divider()

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Key Analytical Findings")
    findings = [
        f"- **Portfolio Conversion:** Out of **{kpis['total_applications']:,}** applications, "
        f"**{kpis['approved_count']:,} ({kpis['approval_rate_pct']:.2f}%)** were approved, "
        f"**{kpis['refused_count']:,} ({kpis['refusal_rate_pct']:.2f}%)** were refused, and "
        f"**{kpis['canceled_count']:,} ({kpis['cancellation_rate_pct']:.2f}%)** were canceled.",
    ]
    if not contract_risk.empty:
        top_ref_ct = contract_risk.iloc[0]
        findings.append(
            f"- **Contract-Type Risk:** `{top_ref_ct['NAME_CONTRACT_TYPE']}` exhibits the highest refusal rate at "
            f"**{top_ref_ct['Refusal_Rate_%']:.2f}%** across **{int(top_ref_ct['Applications']):,}** applications."
        )
    if not yield_risk.empty:
        top_ref_yd = yield_risk.iloc[0]
        findings.append(
            f"- **Yield Pricing Signal:** Yield tier `{top_ref_yd['NAME_YIELD_GROUP']}` shows a refusal rate of "
            f"**{top_ref_yd['Refusal_Rate_%']:.2f}%** (mean risk score **{top_ref_yd['Avg_Risk_Score']:.1f}/100**)."
        )
    if not client_risk.empty:
        rep_row = client_risk[client_risk["NAME_CLIENT_TYPE"] == "Repeater"]
        if not rep_row.empty:
            r0 = rep_row.iloc[0]
            findings.append(
                f"- **Repeat Borrower Concentration:** `Repeater` clients account for "
                f"**{int(r0['Applications']):,}** applications (**{r0['Refusal_Rate_%']:.2f}%** refusal rate)."
            )
    if not reject_df.empty:
        top_code = reject_df.iloc[0]
        findings.append(
            f"- **Top Rejection Driver:** Code `{top_code['CODE_REJECT_REASON']}` explains "
            f"**{top_code['Share_of_Refusals_%']:.2f}%** ({int(top_code['Refused_Count']):,} cases) of all refused applications."
        )
    st.markdown("\n".join(findings))

with col_right:
    st.subheader("Actionable Business Recommendations")
    st.markdown(
        """
        1. **Tighten Pre-Screening on High-Refusal Segments:** Apply automated pre-qualification checks for high-refusal yield tiers and Cash/Revolving applications before full underwriting to cut processing costs.
        2. **Investigate Canceled & Unused Offers:** High cancellation volume (especially in `Cash loans` with zero requested amount) signals drop-off friction; streamline offer delivery and branch follow-up.
        3. **Monitor Large-Ticket & Credit-Expansion Loans:** Applications with `AMT_CREDIT > 500,000` or `CREDIT_TO_APP_RATIO > 1.15` should trigger secondary affordability verification.
        4. **Capture Missing Data at Origination:** Enforce mandatory capture of `NAME_PAYMENT_TYPE`, `NAME_SELLER_INDUSTRY`, and `RATE_INTEREST_PRIMARY` (currently >99% null) to strengthen future risk modeling.
        5. **Track Post-Disbursement Repayment Outcomes:** Link `SK_ID_CURR` application records with actual delinquency/default tables in future iterations to calibrate predictive PD (Probability of Default) models.
        """
    )

st.divider()
st.subheader("Export Filtered Dataset & Summary Reports")
e1, e2 = st.columns(2)
with e1:
    st.download_button(
        label=f"Download Filtered Loan Dataset ({len(filtered):,} rows, CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_loan_applications.csv",
        mime="text/csv",
    )
with e2:
    st.download_button(
        label="Download Segment Risk Summary by Contract Type (CSV)",
        data=contract_risk.to_csv(index=False).encode("utf-8"),
        file_name="contract_type_risk_summary.csv",
        mime="text/csv",
    )
