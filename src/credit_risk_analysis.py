"""Application-level credit risk indicator analysis and segmentation."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

RISK_SCOPE_DISCLAIMER = (
    "Scope Notice: This dataset contains historical loan application and underwriting outcome records "
    "(Approved, Refused, Canceled, Unused offer) and does not include post-disbursement repayment default flags, "
    "applicant income, or applicant age columns. Therefore, this analysis evaluates application-related credit risk "
    "indicators (refusal rates, rejection reason drivers, yield pricing tiers, credit-to-application expansion, "
    "and annuity burden) rather than actual repayment defaults."
)


def enrich_risk_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Create transparent, non-destructive application-level credit risk indicator columns."""
    out = df.copy()

    # Credit-to-Application ratio (>1.0 indicates credit granted exceeded requested amount, e.g. fees/insurance)
    out["CREDIT_TO_APP_RATIO"] = np.where(
        out["AMT_APPLICATION"] > 0,
        (out["AMT_CREDIT"] / out["AMT_APPLICATION"]).round(4),
        np.nan,
    )

    # Periodic Annuity-to-Credit ratio (higher implies heavier installment burden per unit of credit)
    out["ANNUITY_TO_CREDIT_RATIO"] = np.where(
        (out["AMT_CREDIT"] > 0) & out["AMT_ANNUITY"].notna(),
        (out["AMT_ANNUITY"] / out["AMT_CREDIT"]).round(4),
        np.nan,
    )

    # Estimated total scheduled repayment & implied cost markup where annuity & term exist
    out["EST_TOTAL_REPAYMENT"] = np.where(
        out["AMT_ANNUITY"].notna() & out["CNT_PAYMENT"].notna() & (out["CNT_PAYMENT"] > 0),
        (out["AMT_ANNUITY"] * out["CNT_PAYMENT"]).round(2),
        np.nan,
    )
    out["IMPLIED_INTEREST_RATIO"] = np.where(
        out["EST_TOTAL_REPAYMENT"].notna() & (out["AMT_CREDIT"] > 0),
        ((out["EST_TOTAL_REPAYMENT"] - out["AMT_CREDIT"]) / out["AMT_CREDIT"]).round(4),
        np.nan,
    )

    # Credit Amount Bracket
    out["CREDIT_TIER"] = pd.cut(
        out["AMT_CREDIT"],
        bins=[-0.01, 0, 50_000, 150_000, 500_000, np.inf],
        labels=["Zero (0)", "Micro (<=50K)", "Small (50K-150K)", "Medium (150K-500K)", "Large (>500K)"],
    ).astype(str)

    # Transparent Rule-Based Application Risk Indicator Score (0-100)
    score = pd.Series(0.0, index=out.index)
    score += np.where(out["NAME_CONTRACT_STATUS"] == "Refused", 35.0, 0.0)
    score += np.where(out["NAME_CONTRACT_STATUS"] == "Canceled", 10.0, 0.0)
    score += np.where(out["NAME_YIELD_GROUP"] == "high", 20.0, 0.0)
    score += np.where(out["NAME_YIELD_GROUP"] == "middle", 10.0, 0.0)
    score += np.where(out["AMT_CREDIT"] > 500_000, 15.0, 0.0)
    score += np.where(out["CREDIT_TO_APP_RATIO"].fillna(1.0) > 1.15, 10.0, 0.0)
    score += np.where(out["NAME_CLIENT_TYPE"] == "New", 10.0, 0.0)
    score += np.where(out["AMT_DOWN_PAYMENT"].isna() & (out["NAME_CONTRACT_TYPE"] == "Cash loans"), 5.0, 0.0)
    score += np.where(out["NFLAG_INSURED_ON_APPROVAL"].fillna(0) == 0, 5.0, 0.0)

    out["RISK_INDICATOR_SCORE"] = score.clip(0, 100).round(1)
    out["RISK_TIER"] = pd.cut(
        out["RISK_INDICATOR_SCORE"],
        bins=[-0.1, 20, 40, 60, 100],
        labels=["Low Risk Indicator", "Moderate Risk Indicator", "Elevated Risk Indicator", "High Risk Indicator"],
    ).astype(str)

    return out


def summarize_demographic_availability(df: pd.DataFrame) -> dict[str, Any]:
    """Explicitly check whether income or age columns exist in the dataset."""
    has_income = any(c in df.columns for c in ["AMT_INCOME_TOTAL", "INCOME", "ANNUAL_INCOME"])
    has_age = any(c in df.columns for c in ["DAYS_BIRTH", "AGE", "AGE_YEARS"])
    return {
        "has_income_data": has_income,
        "has_age_data": has_age,
        "available_customer_dimensions": [
            col
            for col in [
                "NAME_CLIENT_TYPE",
                "NAME_TYPE_SUITE",
                "CHANNEL_TYPE",
                "NAME_SELLER_INDUSTRY",
                "NAME_PRODUCT_TYPE",
                "NAME_CONTRACT_TYPE",
            ]
            if col in df.columns
        ],
        "note": RISK_SCOPE_DISCLAIMER,
    }


def analyze_segment_risk(df: pd.DataFrame, segment_col: str, min_count: int = 10) -> pd.DataFrame:
    """Compute refusal rates, average credit, yield profile, and risk score by segment."""
    enriched = df if "RISK_INDICATOR_SCORE" in df.columns else enrich_risk_indicators(df)
    if segment_col not in enriched.columns or enriched.empty:
        return pd.DataFrame()

    temp = enriched.assign(
        _is_approved=(enriched["NAME_CONTRACT_STATUS"] == "Approved").astype(int),
        _is_refused=(enriched["NAME_CONTRACT_STATUS"] == "Refused").astype(int),
        _is_canceled=(enriched["NAME_CONTRACT_STATUS"] == "Canceled").astype(int),
        _is_high_yield=(enriched["NAME_YIELD_GROUP"] == "high").astype(int),
    )

    grouped = (
        temp.groupby(segment_col, dropna=False)
        .agg(
            Applications=("AMT_CREDIT", "count"),
            Approved=("_is_approved", "sum"),
            Refused=("_is_refused", "sum"),
            Canceled=("_is_canceled", "sum"),
            High_Yield_Count=("_is_high_yield", "sum"),
            Avg_Credit=("AMT_CREDIT", "mean"),
            Total_Credit=("AMT_CREDIT", "sum"),
            Avg_Credit_App_Ratio=("CREDIT_TO_APP_RATIO", "mean"),
            Avg_Risk_Score=("RISK_INDICATOR_SCORE", "mean"),
        )
        .reset_index()
    )
    grouped = grouped[grouped["Applications"] >= min_count].copy()
    grouped["Approval_Rate_%"] = (grouped["Approved"] / grouped["Applications"] * 100).round(2)
    grouped["Refusal_Rate_%"] = (grouped["Refused"] / grouped["Applications"] * 100).round(2)
    grouped["Cancellation_Rate_%"] = (grouped["Canceled"] / grouped["Applications"] * 100).round(2)
    grouped["High_Yield_Share_%"] = (grouped["High_Yield_Count"] / grouped["Applications"] * 100).round(2)
    grouped["Avg_Credit"] = grouped["Avg_Credit"].round(2)
    grouped["Total_Credit"] = grouped["Total_Credit"].round(2)
    grouped["Avg_Credit_App_Ratio"] = grouped["Avg_Credit_App_Ratio"].round(3)
    grouped["Avg_Risk_Score"] = grouped["Avg_Risk_Score"].round(2)

    return grouped.sort_values("Refusal_Rate_%", ascending=False).reset_index(drop=True)


def analyze_reject_reasons(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze rejection reason codes across refused/non-approved applications."""
    refused = df[df["NAME_CONTRACT_STATUS"] == "Refused"]
    if refused.empty:
        return pd.DataFrame()
    summary = (
        refused.groupby("CODE_REJECT_REASON")
        .agg(
            Refused_Count=("AMT_CREDIT", "count"),
            Total_Refused_Credit=("AMT_CREDIT", "sum"),
            Avg_Refused_Credit=("AMT_CREDIT", "mean"),
            Avg_Requested_App=("AMT_APPLICATION", "mean"),
        )
        .reset_index()
        .sort_values("Refused_Count", ascending=False)
    )
    summary["Share_of_Refusals_%"] = (summary["Refused_Count"] / len(refused) * 100).round(2)
    summary["Total_Refused_Credit"] = summary["Total_Refused_Credit"].round(2)
    summary["Avg_Refused_Credit"] = summary["Avg_Refused_Credit"].round(2)
    summary["Avg_Requested_App"] = summary["Avg_Requested_App"].round(2)
    return summary.reset_index(drop=True)


def analyze_repeat_client_history(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze multi-application customers (SK_ID_CURR appearing multiple times)."""
    cust = (
        df.assign(
            _approved=(df["NAME_CONTRACT_STATUS"] == "Approved").astype(int),
            _refused=(df["NAME_CONTRACT_STATUS"] == "Refused").astype(int),
        )
        .groupby("SK_ID_CURR")
        .agg(
            app_count=("NAME_CONTRACT_STATUS", "count"),
            approved_count=("_approved", "sum"),
            refused_count=("_refused", "sum"),
            total_credit=("AMT_CREDIT", "sum"),
        )
        .reset_index()
    )
    cust["app_bucket"] = pd.cut(
        cust["app_count"],
        bins=[0, 1, 2, 4, 100],
        labels=["1 Application", "2 Applications", "3-4 Applications", "5+ Applications"],
    ).astype(str)

    summary = (
        cust.groupby("app_bucket")
        .agg(
            Customers=("SK_ID_CURR", "count"),
            Total_Applications=("app_count", "sum"),
            Total_Approved=("approved_count", "sum"),
            Total_Refused=("refused_count", "sum"),
            Avg_Customer_Credit=("total_credit", "mean"),
        )
        .reset_index()
    )
    summary["Approval_Rate_%"] = (summary["Total_Approved"] / summary["Total_Applications"] * 100).round(2)
    summary["Refusal_Rate_%"] = (summary["Total_Refused"] / summary["Total_Applications"] * 100).round(2)
    summary["Avg_Customer_Credit"] = summary["Avg_Customer_Credit"].round(2)
    return summary
