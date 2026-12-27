"""Shared Streamlit UI styling, cached data loaders, and interactive sidebar filters."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.credit_risk_analysis import RISK_SCOPE_DISCLAIMER, enrich_risk_indicators
from src.data_cleaning import run_cleaning_pipeline
from src.data_loader import DEFAULT_CLEANED_PATH


def inject_custom_css() -> None:
    """Apply clean banking and financial analytics styling."""
    st.markdown(
        """
        <style>
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-left: 4px solid #1e3a8a;
            border-radius: 8px;
            padding: 12px 16px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        }
        div[data-testid="stMetric"] label {
            color: #475569;
            font-weight: 600;
            font-size: 0.85rem;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #0f172a;
            font-weight: 700;
        }
        .scope-banner {
            background-color: #eff6ff;
            border: 1px solid #bfdbfe;
            border-left: 4px solid #2563eb;
            border-radius: 6px;
            padding: 10px 14px;
            color: #1e3a8a;
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_scope_notice() -> None:
    """Display the analytical scope disclaimer clearly."""
    st.markdown(f'<div class="scope-banner">{RISK_SCOPE_DISCLAIMER}</div>', unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading cleaned loan dataset...")
def get_cleaned_dataframe() -> pd.DataFrame:
    """Load the cleaned CSV (or run the cleaning pipeline if not yet generated) and enrich indicators."""
    if DEFAULT_CLEANED_PATH.exists():
        df = pd.read_csv(DEFAULT_CLEANED_PATH, low_memory=False)
    else:
        df, _ = run_cleaning_pipeline(save_output=True)
    return enrich_risk_indicators(df)


def format_currency(val: float) -> str:
    """Format large currency amounts compactly for KPI cards."""
    abs_val = abs(val)
    if abs_val >= 1_000_000_000:
        return f"${val / 1_000_000_000:,.2f}B"
    if abs_val >= 1_000_000:
        return f"${val / 1_000_000:,.2f}M"
    return f"${val:,.0f}"


def render_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Render standardized multi-dimensional filters in the sidebar and return filtered DataFrame."""
    st.sidebar.header("Portfolio Filters")

    contract_types = sorted(df["NAME_CONTRACT_TYPE"].dropna().unique().tolist())
    sel_contract_types = st.sidebar.multiselect(
        "Contract Type", contract_types, default=contract_types
    )

    statuses = sorted(df["NAME_CONTRACT_STATUS"].dropna().unique().tolist())
    sel_statuses = st.sidebar.multiselect(
        "Contract Status", statuses, default=statuses
    )

    client_types = sorted(df["NAME_CLIENT_TYPE"].dropna().unique().tolist())
    sel_client_types = st.sidebar.multiselect(
        "Client Type", client_types, default=client_types
    )

    product_types = sorted(df["NAME_PRODUCT_TYPE"].dropna().unique().tolist())
    sel_product_types = st.sidebar.multiselect(
        "Product Type", product_types, default=product_types
    )

    industries = sorted(df["NAME_SELLER_INDUSTRY"].dropna().unique().tolist())
    sel_industries = st.sidebar.multiselect(
        "Seller Industry", industries, default=industries
    )

    suites = sorted(df["NAME_TYPE_SUITE"].dropna().unique().tolist())
    sel_suites = st.sidebar.multiselect(
        "Accompanying Suite (Available Demographic)", suites, default=suites
    )

    min_credit = float(df["AMT_CREDIT"].min())
    max_credit = float(df["AMT_CREDIT"].max())
    credit_range = st.sidebar.slider(
        "Credit Amount Range (AMT_CREDIT)",
        min_value=min_credit,
        max_value=max_credit,
        value=(min_credit, max_credit),
        step=10_000.0,
    )

    min_app = float(df["AMT_APPLICATION"].min())
    max_app = float(df["AMT_APPLICATION"].max())
    app_range = st.sidebar.slider(
        "Application Amount Range (AMT_APPLICATION)",
        min_value=min_app,
        max_value=max_app,
        value=(min_app, max_app),
        step=10_000.0,
    )

    mask = (
        df["NAME_CONTRACT_TYPE"].isin(sel_contract_types)
        & df["NAME_CONTRACT_STATUS"].isin(sel_statuses)
        & df["NAME_CLIENT_TYPE"].isin(sel_client_types)
        & df["NAME_PRODUCT_TYPE"].isin(sel_product_types)
        & df["NAME_SELLER_INDUSTRY"].isin(sel_industries)
        & df["NAME_TYPE_SUITE"].isin(sel_suites)
        & df["AMT_CREDIT"].between(credit_range[0], credit_range[1])
        & df["AMT_APPLICATION"].between(app_range[0], app_range[1])
    )
    filtered = df.loc[mask].copy()
    st.sidebar.caption(f"Showing **{len(filtered):,}** of **{len(df):,}** cleaned applications")
    return filtered


def guard_empty_dataframe(df: pd.DataFrame) -> None:
    """Show a friendly warning and halt page rendering if filters leave 0 rows."""
    if df.empty:
        st.warning("No loan applications match the selected filter criteria. Adjust your sidebar filters.")
        st.stop()
