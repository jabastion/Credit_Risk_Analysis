"""Exploratory Data Analysis (EDA) metrics and static Matplotlib/Seaborn figure generation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

NUMERIC_EDA_COLUMNS = [
    "AMT_APPLICATION",
    "AMT_CREDIT",
    "AMT_ANNUITY",
    "AMT_DOWN_PAYMENT",
    "AMT_GOODS_PRICE",
    "RATE_DOWN_PAYMENT",
    "CNT_PAYMENT",
    "DAYS_DECISION",
]

CORRELATION_COLUMNS = [
    "AMT_APPLICATION",
    "AMT_CREDIT",
    "AMT_ANNUITY",
    "AMT_DOWN_PAYMENT",
    "AMT_GOODS_PRICE",
    "RATE_DOWN_PAYMENT",
    "CNT_PAYMENT",
    "DAYS_DECISION",
    "HOUR_APPR_PROCESS_START",
    "NFLAG_INSURED_ON_APPROVAL",
]


def compute_overview_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute top-level banking KPIs for the dashboard and reports."""
    total_apps = int(len(df))
    unique_customers = int(df["SK_ID_CURR"].nunique()) if "SK_ID_CURR" in df.columns else 0
    total_credit = float(df["AMT_CREDIT"].sum()) if "AMT_CREDIT" in df.columns else 0.0
    avg_credit = float(df["AMT_CREDIT"].mean()) if total_apps else 0.0
    median_credit = float(df["AMT_CREDIT"].median()) if total_apps else 0.0
    total_app_amt = float(df["AMT_APPLICATION"].sum()) if "AMT_APPLICATION" in df.columns else 0.0
    avg_app_amt = float(df["AMT_APPLICATION"].mean()) if total_apps else 0.0
    avg_annuity = float(df["AMT_ANNUITY"].dropna().mean()) if df["AMT_ANNUITY"].notna().any() else 0.0

    status_counts = df["NAME_CONTRACT_STATUS"].value_counts()
    approved_cnt = int(status_counts.get("Approved", 0))
    refused_cnt = int(status_counts.get("Refused", 0))
    canceled_cnt = int(status_counts.get("Canceled", 0))
    unused_cnt = int(status_counts.get("Unused offer", 0))

    approval_rate = round(approved_cnt / total_apps * 100, 2) if total_apps else 0.0
    refusal_rate = round(refused_cnt / total_apps * 100, 2) if total_apps else 0.0
    cancellation_rate = round(canceled_cnt / total_apps * 100, 2) if total_apps else 0.0

    return {
        "total_applications": total_apps,
        "unique_customers": unique_customers,
        "total_credit_amount": round(total_credit, 2),
        "avg_credit_amount": round(avg_credit, 2),
        "median_credit_amount": round(median_credit, 2),
        "total_application_amount": round(total_app_amt, 2),
        "avg_application_amount": round(avg_app_amt, 2),
        "avg_annuity_amount": round(avg_annuity, 2),
        "approved_count": approved_cnt,
        "refused_count": refused_cnt,
        "canceled_count": canceled_cnt,
        "unused_offer_count": unused_cnt,
        "approval_rate_pct": approval_rate,
        "refusal_rate_pct": refusal_rate,
        "cancellation_rate_pct": cancellation_rate,
    }


def compute_missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize missing values per column sorted by missing percentage."""
    missing = df.isna().sum()
    pct = (missing / max(len(df), 1) * 100).round(2)
    summary = pd.DataFrame(
        {
            "column_name": df.columns,
            "missing_count": missing.values,
            "missing_pct": pct.values,
            "non_null_count": df.notna().sum().values,
            "dtype": [str(t) for t in df.dtypes],
        }
    )
    return summary.sort_values("missing_pct", ascending=False).reset_index(drop=True)


def compute_numeric_summary(df: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    """Compute descriptive statistics including skewness and IQR for numerical features."""
    cols = [c for c in (columns or NUMERIC_EDA_COLUMNS) if c in df.columns]
    records: list[dict[str, Any]] = []
    for col in cols:
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if s.empty:
            continue
        q1 = float(s.quantile(0.25))
        q3 = float(s.quantile(0.75))
        records.append(
            {
                "column": col,
                "count": int(len(s)),
                "mean": round(float(s.mean()), 2),
                "std": round(float(s.std()), 2),
                "min": round(float(s.min()), 2),
                "q1_25%": round(q1, 2),
                "median_50%": round(float(s.median()), 2),
                "q3_75%": round(q3, 2),
                "p95_95%": round(float(s.quantile(0.95)), 2),
                "max": round(float(s.max()), 2),
                "iqr": round(q3 - q1, 2),
                "skewness": round(float(s.skew()), 3),
            }
        )
    return pd.DataFrame(records)


def compute_categorical_breakdown(
    df: pd.DataFrame, column: str, top_n: int = 15
) -> pd.DataFrame:
    """Compute counts, share %, and credit totals for a categorical column."""
    if column not in df.columns or df.empty:
        return pd.DataFrame()
    grouped = (
        df.groupby(column, dropna=False)
        .agg(
            application_count=("AMT_CREDIT", "count"),
            total_credit=("AMT_CREDIT", "sum"),
            avg_credit=("AMT_CREDIT", "mean"),
            avg_application=("AMT_APPLICATION", "mean"),
        )
        .reset_index()
        .sort_values("application_count", ascending=False)
        .head(top_n)
    )
    total = max(len(df), 1)
    grouped["share_pct"] = (grouped["application_count"] / total * 100).round(2)
    grouped["total_credit"] = grouped["total_credit"].round(2)
    grouped["avg_credit"] = grouped["avg_credit"].round(2)
    grouped["avg_application"] = grouped["avg_application"].round(2)
    return grouped.reset_index(drop=True)


def compute_bivariate_status_breakdown(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Compute Approved/Refused/Canceled/Unused counts and rates grouped by a category."""
    if group_col not in df.columns or df.empty:
        return pd.DataFrame()

    ct = pd.crosstab(df[group_col], df["NAME_CONTRACT_STATUS"])
    for status in ["Approved", "Refused", "Canceled", "Unused offer"]:
        if status not in ct.columns:
            ct[status] = 0
    ct["Total"] = ct.sum(axis=1)
    ct["Approval_Rate_%"] = np.where(ct["Total"] > 0, (ct["Approved"] / ct["Total"] * 100).round(2), 0.0)
    ct["Refusal_Rate_%"] = np.where(ct["Total"] > 0, (ct["Refused"] / ct["Total"] * 100).round(2), 0.0)
    ct["Cancellation_Rate_%"] = np.where(ct["Total"] > 0, (ct["Canceled"] / ct["Total"] * 100).round(2), 0.0)

    fin = df.groupby(group_col).agg(
        Total_Credit=("AMT_CREDIT", "sum"),
        Avg_Credit=("AMT_CREDIT", "mean"),
        Avg_Annuity=("AMT_ANNUITY", "mean"),
    )
    merged = ct.join(fin).reset_index()
    merged["Total_Credit"] = merged["Total_Credit"].round(2)
    merged["Avg_Credit"] = merged["Avg_Credit"].round(2)
    merged["Avg_Annuity"] = merged["Avg_Annuity"].round(2)
    return merged.sort_values("Total", ascending=False).reset_index(drop=True)


def compute_correlation_matrix(df: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    """Compute Pearson correlation matrix on available numeric features."""
    cols = [c for c in (columns or CORRELATION_COLUMNS) if c in df.columns]
    numeric_df = df[cols].apply(pd.to_numeric, errors="coerce")
    return numeric_df.corr().round(3)


def compute_application_timing(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Summarize application volume and approval rates by weekday and hour."""
    day_order = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
    by_day = compute_bivariate_status_breakdown(df, "WEEKDAY_APPR_PROCESS_START")
    if not by_day.empty:
        by_day["sort_idx"] = by_day["WEEKDAY_APPR_PROCESS_START"].apply(
            lambda d: day_order.index(d) if d in day_order else 99
        )
        by_day = by_day.sort_values("sort_idx").drop(columns=["sort_idx"]).reset_index(drop=True)

    by_hour = (
        df.assign(_approved=(df["NAME_CONTRACT_STATUS"] == "Approved").astype(int))
        .groupby("HOUR_APPR_PROCESS_START")
        .agg(
            Total=("AMT_CREDIT", "count"),
            Approved=("_approved", "sum"),
            Avg_Credit=("AMT_CREDIT", "mean"),
        )
        .reset_index()
        .sort_values("HOUR_APPR_PROCESS_START")
    )
    by_hour["Approval_Rate_%"] = (by_hour["Approved"] / by_hour["Total"] * 100).round(2)
    by_hour["Avg_Credit"] = by_hour["Avg_Credit"].round(2)
    return by_day, by_hour


def generate_static_eda_plots(df: pd.DataFrame, output_dir: str | Path) -> list[Path]:
    """Generate clean Matplotlib/Seaborn EDA charts for notebooks and reports."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")
    saved_paths: list[Path] = []

    # 1. Contract Status Distribution
    fig, ax = plt.subplots(figsize=(8, 4.5))
    status_counts = df["NAME_CONTRACT_STATUS"].value_counts()
    sns.barplot(x=status_counts.index, y=status_counts.values, hue=status_counts.index, legend=False, ax=ax, palette=["#16a34a", "#dc2626", "#f59e0b", "#64748b"])
    ax.set_title("Loan Application Status Distribution", fontsize=13, fontweight="bold")
    ax.set_xlabel("Contract Status")
    ax.set_ylabel("Applications")
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height()):,}", (p.get_x() + p.get_width() / 2, p.get_height()), ha="center", va="bottom", fontsize=9)
    path1 = out / "01_contract_status_distribution.png"
    fig.tight_layout()
    fig.savefig(path1, dpi=150)
    plt.close(fig)
    saved_paths.append(path1)

    # 2. Credit & Application Amount Distribution (log/capped for readability)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    credit_pos = df.loc[df["AMT_CREDIT"] > 0, "AMT_CREDIT"]
    app_pos = df.loc[df["AMT_APPLICATION"] > 0, "AMT_APPLICATION"]
    sns.histplot(credit_pos.clip(upper=credit_pos.quantile(0.99)), bins=40, kde=True, ax=axes[0], color="#1d4ed8")
    axes[0].set_title("Granted Credit Amount Distribution (<=99th Pct)", fontweight="bold")
    axes[0].set_xlabel("AMT_CREDIT")
    sns.histplot(app_pos.clip(upper=app_pos.quantile(0.99)), bins=40, kde=True, ax=axes[1], color="#0f766e")
    axes[1].set_title("Requested Application Amount Distribution (<=99th Pct)", fontweight="bold")
    axes[1].set_xlabel("AMT_APPLICATION")
    path2 = out / "02_credit_and_application_distributions.png"
    fig.tight_layout()
    fig.savefig(path2, dpi=150)
    plt.close(fig)
    saved_paths.append(path2)

    # 3. Contract Type vs Status Heatmap / Grouped Bar
    ct_summary = compute_bivariate_status_breakdown(df, "NAME_CONTRACT_TYPE")
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    sns.barplot(data=ct_summary, x="NAME_CONTRACT_TYPE", y="Approval_Rate_%", hue="NAME_CONTRACT_TYPE", legend=False, ax=ax, palette="Blues_d")
    ax.set_title("Approval Rate (%) by Contract Type", fontsize=13, fontweight="bold")
    ax.set_xlabel("Contract Type")
    ax.set_ylabel("Approval Rate (%)")
    ax.set_ylim(0, 100)
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.1f}%", (p.get_x() + p.get_width() / 2, p.get_height()), ha="center", va="bottom", fontsize=9)
    path3 = out / "03_approval_rate_by_contract_type.png"
    fig.tight_layout()
    fig.savefig(path3, dpi=150)
    plt.close(fig)
    saved_paths.append(path3)

    # 4. Correlation Heatmap
    corr = compute_correlation_matrix(df)
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, linewidths=0.5, ax=ax)
    ax.set_title("Numerical Feature Correlation Matrix", fontsize=13, fontweight="bold")
    path4 = out / "04_correlation_heatmap.png"
    fig.tight_layout()
    fig.savefig(path4, dpi=150)
    plt.close(fig)
    saved_paths.append(path4)

    return saved_paths
