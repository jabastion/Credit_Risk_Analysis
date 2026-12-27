"""End-to-end Streamlit AppTest validation for app.py and all 6 dashboard pages."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PAGES = [
    PROJECT_ROOT / "app.py",
    PROJECT_ROOT / "pages" / "1_Overview.py",
    PROJECT_ROOT / "pages" / "2_Loan_Analysis.py",
    PROJECT_ROOT / "pages" / "3_Customer_Analysis.py",
    PROJECT_ROOT / "pages" / "4_Credit_Risk_Analysis.py",
    PROJECT_ROOT / "pages" / "5_SQL_Analytics.py",
    PROJECT_ROOT / "pages" / "6_Insights_and_Reports.py",
]


@pytest.mark.parametrize("page_path", PAGES, ids=[p.name for p in PAGES])
def test_streamlit_page_renders_without_error(page_path: Path) -> None:
    at = AppTest.from_file(str(page_path), default_timeout=60)
    at.run()
    assert not at.exception, f"Exception on {page_path.name}: {at.exception}"
