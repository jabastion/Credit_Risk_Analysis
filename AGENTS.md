# AGENTS.md

## Environment & commands
- Use `.\.venv\Scripts\python.exe -m <tool>` (not `.venv\Scripts\*.exe` wrappers); Windows Application Control can block the `.exe` scripts.
- Launch dashboard: `.\.venv\Scripts\python.exe -m streamlit run app.py`. Streamlit uses the next free port (8501/8502 may be occupied — read the printed Local URL).
- Full verification: `.\.venv\Scripts\python.exe -m pytest -q` (14 tests, ~100s). Focused runs: `.\.venv\Scripts\python.exe -m pytest tests/test_pipeline.py::test_all_20_sql_queries_live_mysql` or `.\.venv\Scripts\python.exe -m pytest tests/test_streamlit_pages.py`.
- Bootstrap order when artifacts are missing: `-m src.data_loader` → `-m src.data_cleaning` (writes `data/processed/loan_data_cleaned.csv`) → `-m src.database` (creates MySQL schema and bulk-loads 49,896 rows).
- No linter, formatter, typechecker, CI, or `pyproject.toml` config exists; pytest is the only automated check.

## Data & DB wiring
- Raw data is split horizontally and merged **positionally by row index, not a key** in `src/data_loader.load_split_loan_dataset`: `Loan_data_1st_half.csv` (18 cols) + `Loan_data_2nd_half.json` (18 cols) → 50,000 × 36. Equal row counts are required; identical overlapping columns are dropped, conflicting ones raise.
- `loan_data_cleaned.csv` has 36 columns and **no `APPLICATION_ID`**. MySQL (`sql/schema.sql`, auto-increment) and the SQLite mirror (`src/database.sync_sqlite_fallback`, 1..N) add it; queries 2, 11, and 12 in `src/sql_queries.py` select `APPLICATION_ID`, so they cannot run directly against the cleaned CSV.
- `src/database.execute_sql_query` always tries MySQL first. The SQLite mirror (`data/processed/credit_risk_analysis.db`) is used only when MySQL fails **and** `ALLOW_SQLITE_FALLBACK=true` in `.env` (gitignored; `DBConfig.from_env()` reloads it with `override=True`). `python -m src.database` rebuilds the SQLite mirror only when MySQL is unreachable.

## Testing quirks
- `tests/test_pipeline.py::test_all_20_sql_queries_live_mysql` requires live MySQL 8.0 with `credit_risk_analysis.loan_data` containing exactly 49,896 rows and asserts `backend == "mysql"`; `ALLOW_SQLITE_FALLBACK=true` does not satisfy it.
- `test_all_20_sql_queries` deliberately forces SQLite by monkeypatching `DB_PASSWORD` and calling `sync_sqlite_fallback`. Other tests hard-code 50,000 raw / 104 duplicates / 49,896 cleaned / 36 columns and require all 20 query IDs to return non-empty results.
- `tests/test_streamlit_pages.py` uses `streamlit.testing.v1.AppTest` to render `app.py` plus all 6 `pages/*.py` (60s timeout each).

## Domain & app constraints
- The dataset has no post-disbursement default flags, income, or age. `RISK_INDICATOR_SCORE`, `RISK_TIER`, and dashboard copy are application-level risk indicators only (`RISK_SCOPE_DISCLAIMER` in `src/credit_risk_analysis.py`) — do not present them as default prediction.
- `app.py` and pages 1–4, 6 read the cleaned CSV via cached `src/ui_helpers.get_cleaned_dataframe()` (which enriches risk indicators on load); `pages/5_SQL_Analytics.py` executes SQL directly instead. Shared sidebar filters come from `render_sidebar_filters()`, and `guard_empty_dataframe()` calls `st.stop()` on zero rows.
- `scripts/build_notebooks.py` regenerates (overwrites) notebooks under `notebooks/`; `scripts/extract_summary.py` re-runs cleaning, 13 SQL queries, and static figure generation.
