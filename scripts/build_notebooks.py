"""Generate Jupyter notebooks for Data Cleaning and Exploratory Data Analysis."""

from __future__ import annotations

from pathlib import Path
import nbformat as nbf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"


def build_data_cleaning_notebook() -> Path:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# 1. Data Loading, Cleaning & Preprocessing\n\n"
            "**Project:** Credit Risk Analysis & Loan Repayment Behaviour Using EDA\n\n"
            "This notebook loads the horizontally split loan dataset (`Loan_data_1st_half.csv` and "
            "`Loan_data_2nd_half.json`), inspects schema and missingness, removes exact duplicate records, "
            "normalizes sentinel values (`365243.0` in `DAYS_*` and `-1` in `SELLERPLACE_AREA`), profiles "
            "outliers via IQR, and persists the cleaned dataset to `data/processed/loan_data_cleaned.csv`."
        ),
        nbf.v4.new_code_cell(
            "import sys\nfrom pathlib import Path\n\n"
            "PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
            "if str(PROJECT_ROOT) not in sys.path:\n    sys.path.insert(0, str(PROJECT_ROOT))\n\n"
            "import pandas as pd\n"
            "from src.data_loader import load_raw_dataset, inspect_dataset, DEFAULT_CLEANED_PATH\n"
            "from src.data_cleaning import clean_loan_dataset, save_cleaned_dataset, detect_outliers_iqr"
        ),
        nbf.v4.new_code_cell(
            "raw_df = load_raw_dataset()\n"
            "raw_info = inspect_dataset(raw_df)\n"
            "print(f\"Raw dataset shape: {raw_info['rows']:,} rows x {raw_info['columns']} columns\")\n"
            "print(f\"Memory usage: {raw_info['memory_mb']} MB | Exact duplicates: {raw_info['duplicate_rows']}\")\n"
            "raw_info['schema']"
        ),
        nbf.v4.new_code_cell(
            "raw_df.head(5)"
        ),
        nbf.v4.new_markdown_cell(
            "## Cleaning & Preprocessing Pipeline\n\n"
            "Key cleaning rules applied:\n"
            "1. Remove exact duplicate rows across all 36 columns (preserving distinct applications per `SK_ID_CURR`).\n"
            "2. Replace Home Credit sentinel `365243.0` in temporal `DAYS_*` columns with `NaN`/`NULL`.\n"
            "3. Replace sentinel `-1` in `SELLERPLACE_AREA` with `NaN`/`NULL`.\n"
            "4. Impute missing categorical labels (`NAME_TYPE_SUITE` -> `'Not Specified'`, `PRODUCT_COMBINATION` -> `'Unknown'`).\n"
            "5. Enforce integer, nullable-integer, and floating-point data types.\n"
            "6. Retain legitimate high-credit and high-down-payment outliers for risk analysis."
        ),
        nbf.v4.new_code_cell(
            "cleaned_df, report = clean_loan_dataset(raw_df)\n"
            "output_path = save_cleaned_dataset(cleaned_df, DEFAULT_CLEANED_PATH)\n"
            "print(f'Cleaned shape: {report.cleaned_rows:,} rows x {report.cleaned_columns} columns')\n"
            "print(f'Exact duplicates removed: {report.exact_duplicates_removed}')\n"
            "print('Sentinel 365243 replaced:', report.sentinel_days_replaced)\n"
            "print('SELLERPLACE_AREA < 0 replaced:', report.sellerplace_negative_replaced)\n"
            "print(f'Saved cleaned CSV to: {output_path}')\n"
            "for d in report.decisions:\n    print(' -', d)"
        ),
        nbf.v4.new_code_cell(
            "outlier_df = detect_outliers_iqr(cleaned_df)\n"
            "outlier_df"
        ),
    ]
    nb["cells"] = cells
    out = NOTEBOOKS_DIR / "data_cleaning.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, out)
    return out


def build_eda_notebook() -> Path:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# 2. Exploratory Data Analysis (EDA) & Credit Risk Indicators\n\n"
            "**Project:** Credit Risk Analysis & Loan Repayment Behaviour Using EDA\n\n"
            "Note on Dataset Scope: This dataset captures historical loan applications and underwriting "
            "decisions (`Approved`, `Refused`, `Canceled`, `Unused offer`). Because no repayment default target, "
            "income, or age column is included, this notebook analyzes **application-level credit risk indicators** "
            "(refusal rates, rejection reason codes, yield pricing tiers, credit expansion ratios, and annuity burden)."
        ),
        nbf.v4.new_code_cell(
            "import sys\nfrom pathlib import Path\n\n"
            "PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
            "if str(PROJECT_ROOT) not in sys.path:\n    sys.path.insert(0, str(PROJECT_ROOT))\n\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n"
            "import seaborn as sns\n"
            "from src.data_loader import DEFAULT_CLEANED_PATH\n"
            "from src.data_cleaning import run_cleaning_pipeline\n"
            "from src.eda_analysis import (\n"
            "    compute_overview_kpis, compute_missing_summary, compute_numeric_summary,\n"
            "    compute_bivariate_status_breakdown, compute_correlation_matrix, generate_static_eda_plots\n"
            ")\n"
            "from src.credit_risk_analysis import enrich_risk_indicators, analyze_segment_risk, analyze_reject_reasons\n\n"
            "if DEFAULT_CLEANED_PATH.exists():\n"
            "    df = pd.read_csv(DEFAULT_CLEANED_PATH, low_memory=False)\n"
            "else:\n"
            "    df, _ = run_cleaning_pipeline(save_output=True)\n"
            "df = enrich_risk_indicators(df)\n"
            "print(f'Loaded cleaned dataset: {df.shape[0]:,} rows x {df.shape[1]} columns')"
        ),
        nbf.v4.new_code_cell(
            "kpis = compute_overview_kpis(df)\n"
            "pd.Series(kpis, name='Portfolio KPI')"
        ),
        nbf.v4.new_code_cell(
            "compute_numeric_summary(df)"
        ),
        nbf.v4.new_code_cell(
            "compute_bivariate_status_breakdown(df, 'NAME_CONTRACT_TYPE')"
        ),
        nbf.v4.new_code_cell(
            "compute_bivariate_status_breakdown(df, 'NAME_CLIENT_TYPE')"
        ),
        nbf.v4.new_code_cell(
            "analyze_segment_risk(df, 'NAME_YIELD_GROUP')"
        ),
        nbf.v4.new_code_cell(
            "analyze_reject_reasons(df)"
        ),
        nbf.v4.new_code_cell(
            "corr = compute_correlation_matrix(df)\n"
            "corr"
        ),
        nbf.v4.new_code_cell(
            "saved = generate_static_eda_plots(df, PROJECT_ROOT / 'reports' / 'figures')\n"
            "print('Generated static EDA charts:')\n"
            "for p in saved:\n    print(' -', p)"
        ),
    ]
    nb["cells"] = cells
    out = NOTEBOOKS_DIR / "exploratory_data_analysis.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, out)
    return out


if __name__ == "__main__":
    p1 = build_data_cleaning_notebook()
    p2 = build_eda_notebook()
    print(f"Created {p1} and {p2}")
