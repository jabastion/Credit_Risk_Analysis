"""Automated test suite for data loading, cleaning, EDA, risk indicators, and 20 SQL queries."""

from __future__ import annotations

import pandas as pd
import pytest

from src.credit_risk_analysis import (
    analyze_reject_reasons,
    analyze_repeat_client_history,
    analyze_segment_risk,
    enrich_risk_indicators,
)
from src.data_cleaning import SENTINEL_DAYS_VALUE, clean_loan_dataset, detect_outliers_iqr
from src.data_loader import inspect_dataset, load_raw_dataset
from src.database import DBConfig, get_table_row_count, sync_sqlite_fallback
from src.database import test_mysql_connection as check_mysql_connection
from src.eda_analysis import (
    compute_bivariate_status_breakdown,
    compute_correlation_matrix,
    compute_missing_summary,
    compute_numeric_summary,
    compute_overview_kpis,
)
from src.sql_queries import SQL_QUERIES, run_predefined_query


@pytest.fixture(scope="module")
def raw_df() -> pd.DataFrame:
    return load_raw_dataset()


@pytest.fixture(scope="module")
def cleaned_df(raw_df: pd.DataFrame) -> pd.DataFrame:
    cleaned, _ = clean_loan_dataset(raw_df)
    return cleaned


def test_raw_dataset_load(raw_df: pd.DataFrame) -> None:
    assert raw_df.shape == (50000, 36)
    info = inspect_dataset(raw_df)
    assert info["rows"] == 50000
    assert info["columns"] == 36
    assert info["duplicate_rows"] == 104


def test_cleaning_removes_duplicates_and_sentinels(raw_df: pd.DataFrame) -> None:
    cleaned, report = clean_loan_dataset(raw_df)
    assert report.exact_duplicates_removed == 104
    assert cleaned.shape == (49896, 36)
    assert cleaned.duplicated().sum() == 0
    for col in ["DAYS_FIRST_DRAWING", "DAYS_FIRST_DUE", "DAYS_LAST_DUE_1ST_VERSION", "DAYS_LAST_DUE", "DAYS_TERMINATION"]:
        assert (cleaned[col] == SENTINEL_DAYS_VALUE).sum() == 0
    assert (cleaned["SELLERPLACE_AREA"].dropna() < 0).sum() == 0
    assert cleaned["NAME_TYPE_SUITE"].isna().sum() == 0
    assert cleaned["PRODUCT_COMBINATION"].isna().sum() == 0


def test_outlier_detection_preserves_rows(cleaned_df: pd.DataFrame) -> None:
    outliers = detect_outliers_iqr(cleaned_df)
    assert not outliers.empty
    assert "AMT_CREDIT" in outliers["column"].values


def test_eda_metrics(cleaned_df: pd.DataFrame) -> None:
    kpis = compute_overview_kpis(cleaned_df)
    assert kpis["total_applications"] == 49896
    assert kpis["approved_count"] + kpis["refused_count"] + kpis["canceled_count"] + kpis["unused_offer_count"] == 49896
    assert 0 < kpis["approval_rate_pct"] < 100

    missing = compute_missing_summary(cleaned_df)
    assert len(missing) == 36
    assert not compute_numeric_summary(cleaned_df).empty
    assert not compute_bivariate_status_breakdown(cleaned_df, "NAME_CONTRACT_TYPE").empty
    corr = compute_correlation_matrix(cleaned_df)
    assert corr.shape[0] == corr.shape[1]


def test_credit_risk_indicators(cleaned_df: pd.DataFrame) -> None:
    enriched = enrich_risk_indicators(cleaned_df)
    assert "RISK_INDICATOR_SCORE" in enriched.columns
    assert "RISK_TIER" in enriched.columns
    assert enriched["RISK_INDICATOR_SCORE"].between(0, 100).all()
    assert not analyze_segment_risk(enriched, "NAME_YIELD_GROUP").empty
    assert not analyze_reject_reasons(enriched).empty
    assert not analyze_repeat_client_history(enriched).empty


def test_all_20_sql_queries(cleaned_df: pd.DataFrame, monkeypatch: pytest.MonkeyPatch) -> None:
    sync_sqlite_fallback(cleaned_df)
    monkeypatch.setenv("ALLOW_SQLITE_FALLBACK", "true")
    monkeypatch.setenv("DB_PASSWORD", "__force_sqlite_fallback_for_unit_test__")

    assert len(SQL_QUERIES) == 20
    for q in SQL_QUERIES:
        res, meta, backend = run_predefined_query(q["id"], apply_preview_limit=True)
        assert meta["id"] == q["id"]
        assert isinstance(res, pd.DataFrame)
        assert len(res) > 0, f"Query {q['id']} returned empty result"
        assert backend in {"mysql", "sqlite"}


def test_all_20_sql_queries_live_mysql() -> None:
    cfg = DBConfig.from_env()
    ok, msg = check_mysql_connection(cfg)
    assert ok, f"Expected live MySQL connection, got: {msg}"
    row_count, count_backend = get_table_row_count(cfg)
    assert count_backend == "mysql"
    assert row_count == 49896

    for q in SQL_QUERIES:
        res, meta, backend = run_predefined_query(q["id"], config=cfg, apply_preview_limit=True)
        assert meta["id"] == q["id"]
        assert backend == "mysql"
        assert len(res) > 0, f"MySQL Query {q['id']} returned empty result"
