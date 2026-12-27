# Credit Risk Analysis & Loan Repayment Behaviour Using Exploratory Data Analysis (EDA)

A complete, end-to-end **Data Analytics, SQL Engineering, and Streamlit Dashboard** project built on real loan application records (`Loan_data_1st_half.csv` + `Loan_data_2nd_half.json`).

---

## Project Overview & Problem Statement

Financial institutions face high underwriting and credit-portfolio risks when evaluating loan applicants across diverse products, channels, and customer histories. This project builds a modular Python + MySQL + Streamlit pipeline to:

1. **Ingest & Merge** horizontally split CSV and JSON loan application datasets (50,000 rows x 36 columns).
2. **Clean & Preprocess** exact duplicates, Home Credit temporal sentinel values (`365243.0`), negative seller area sentinels (`-1`), missing categories, and data types.
3. **Perform Comprehensive EDA** (univariate, bivariate, correlation, missingness, and IQR outlier profiling) using Pandas, NumPy, Matplotlib, Seaborn, and Plotly.
4. **Analyze Credit Risk Indicators** across contract types, client types, repeat-application cohorts, yield pricing tiers, seller industries, and rejection reason codes.
5. **Integrate with MySQL 8.0** (`credit_risk_analysis.loan_data`) using bulk batched inserts and `.env` credential management, and execute **all 20 mandatory analytical SQL queries**.
6. **Serve an Interactive 6-Page Streamlit Dashboard** with multi-dimensional sidebar filters, KPI cards, Plotly visuals, live SQL query execution, and CSV exports.

> **Analytical Scope Disclaimer:** The provided 36-column dataset contains historical loan application and underwriting status records (`Approved`, `Refused`, `Canceled`, `Unused offer`) without post-disbursement repayment default flags, applicant income, or applicant age. Accordingly, this system measures **application-level credit risk indicators** rather than actual post-disbursement loan defaults.

---

## Technology Stack

- **Language:** Python 3.13
- **Data Processing:** Pandas, NumPy
- **Visualization:** Plotly, Matplotlib, Seaborn
- **Database & SQL:** MySQL 8.0, `mysql-connector-python`, SQLite (optional local fallback)
- **Web Dashboard:** Streamlit (Multipage App)
- **Notebooks & Testing:** Jupyter (`nbformat`, `nbclient`), `pytest`, `python-dotenv`

---

## Project Architecture

```text
Project_001/
├── app.py                              # Streamlit main entry page
├── requirements.txt                    # Python dependencies
├── .env.example                        # Environment variable template
├── .gitignore
├── README.md
├── .streamlit/
│   └── config.toml                     # Banking analytics UI theme
├── data/
│   ├── raw/
│   │   ├── Loan_data_1st_half.csv      # 50,000 rows x 18 columns
│   │   └── Loan_data_2nd_half.json     # 50,000 rows x 18 columns
│   └── processed/
│       ├── loan_data_cleaned.csv       # 49,896 cleaned rows x 36 columns
│       └── credit_risk_analysis.db     # Optional local SQLite mirror
├── notebooks/
│   ├── data_cleaning.ipynb             # Executed cleaning & outlier notebook
│   └── exploratory_data_analysis.ipynb # Executed EDA & risk analysis notebook
├── pages/
│   ├── 1_Overview.py                   # Portfolio KPIs, status mix, missing audit
│   ├── 2_Loan_Analysis.py              # Credit, application, annuity, down payment EDA
│   ├── 3_Customer_Analysis.py          # Client types, repeat cohorts, channels, timing
│   ├── 4_Credit_Risk_Analysis.py       # Risk tiers, yield pricing, rejection drivers
│   ├── 5_SQL_Analytics.py              # Interactive runner for all 20 SQL queries
│   └── 6_Insights_and_Reports.py       # Dynamic findings, recommendations & CSV exports
├── reports/
│   ├── business_insights.md            # Executive findings & recommendations
│   └── figures/                        # High-res Matplotlib/Seaborn PNG plots
├── scripts/
│   ├── build_notebooks.py              # Notebook generator script
│   └── extract_summary.py              # Summary & static figure generator
├── sql/
│   ├── schema.sql                      # MySQL database & loan_data table DDL
│   └── 20_analytical_queries.sql       # All 20 mandatory SQL queries
├── src/
│   ├── data_loader.py                  # CSV/JSON/Excel loader & schema inspector
│   ├── data_cleaning.py                # Deduplication, sentinel & type cleaning
│   ├── eda_analysis.py                 # KPIs, distributions, correlations & PNG plots
│   ├── credit_risk_analysis.py         # Application risk scoring & segment analytics
│   ├── database.py                     # MySQL 8.0 connection, DDL & bulk insert
│   ├── sql_queries.py                  # 20 SQL query registry + chart configs
│   ├── visualizations.py               # Reusable Plotly banking charts
│   └── ui_helpers.py                   # Shared Streamlit CSS, caching & sidebar filters
└── tests/
    └── test_pipeline.py                # Automated pytest suite
```

---

## Dataset Information

- **Raw Volume:** 50,000 loan applications split horizontally across:
  - `data/raw/Loan_data_1st_half.csv` (18 columns: customer ID, contract type, financial amounts, timing, status, payment type)
  - `data/raw/Loan_data_2nd_half.json` (18 columns: rejection reason, suite, client type, goods category, portfolio, product type, channel, seller industry, yield group, repayment schedule days, insurance flag)
- **Cleaned Volume:** **49,896 unique rows** across **44,471 unique customers (`SK_ID_CURR`)** after removing **104 exact duplicate rows**.
- **Key Cleaning Steps:**
  - Replaced `365243.0` sentinel values in `DAYS_FIRST_DRAWING` (29,091), `DAYS_FIRST_DUE` (1,290), `DAYS_LAST_DUE_1ST_VERSION` (2,715), `DAYS_LAST_DUE` (6,545), and `DAYS_TERMINATION` (6,960) with `NULL/NaN`.
  - Replaced `21,076` negative sentinel values (`-1`) in `SELLERPLACE_AREA` with `NULL/NaN`.
  - Imputed `NAME_TYPE_SUITE` nulls as `'Not Specified'` and `PRODUCT_COMBINATION` nulls as `'Unknown'`.
  - Preserved structural nulls (`RATE_INTEREST_PRIMARY` / `RATE_INTEREST_PRIVILEGED` 99.67% missing) and legitimate high-credit outliers.

---

## Setup & Installation Instructions

### 1. Python Environment Setup

```powershell
# Clone / navigate to workspace
cd c:\Users\aaa\Downloads\Project_001

# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configure MySQL Credentials (`.env`)

Copy `.env.example` to `.env` and enter your MySQL 8.0 password:

```ini
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password_here
DB_NAME=credit_risk_analysis
ALLOW_SQLITE_FALLBACK=false
```

*(Never commit `.env` to Git; it is ignored via `.gitignore`.)*

### 3. Run Data Loading & Cleaning Pipeline

```powershell
.\.venv\Scripts\python.exe -m src.data_loader
.\.venv\Scripts\python.exe -m src.data_cleaning
```

This creates `data/processed/loan_data_cleaned.csv`.

### 4. Create MySQL Database & Import Cleaned Data

Option A — Automatic Python setup + bulk import (recommended):

```powershell
.\.venv\Scripts\python.exe -m src.database
```

Option B — Manual schema creation in MySQL CLI / Workbench:

```sql
SOURCE sql/schema.sql;
```

Then run `.\.venv\Scripts\python.exe -m src.database` to bulk-load all 49,896 rows into `credit_risk_analysis.loan_data`.

### 5. Execute the 20 SQL Analytical Queries

- **Via MySQL:** Run `sql/20_analytical_queries.sql` in MySQL Workbench or `mysql` CLI.
- **Via Streamlit:** Open the **SQL Analytics** page (`pages/5_SQL_Analytics.py`) to run any of the 20 queries interactively with charts and CSV download.

### 6. Run EDA & Notebooks

```powershell
# Generate summary metrics and Matplotlib/Seaborn charts in reports/figures/
.\.venv\Scripts\python.exe scripts\extract_summary.py

# Open Jupyter notebooks
.\.venv\Scripts\python.exe -m jupyter lab notebooks\
```

### 7. Launch the Streamlit Application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### 8. Run Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

---

## Dashboard Feature Descriptions

- **Home (`app.py`):** Executive summary KPIs, MySQL connection health, navigation guide, and cleaned dataset preview.
- **1. Overview:** Portfolio conversion metrics (`63.90%` approval, `17.34%` refusal, `17.04%` cancellation), contract-status donut & stacked bars, and column missingness audit.
- **2. Loan Analysis:** Contract type comparison, distributions for `AMT_CREDIT`, `AMT_APPLICATION`, `AMT_ANNUITY`, and `AMT_DOWN_PAYMENT`, status boxplots, top product combinations, and correlation heatmap.
- **3. Customer Analysis:** `NAME_CLIENT_TYPE` comparison, `SK_ID_CURR` repeat-application cohort analysis, accompanying suite (`NAME_TYPE_SUITE`), channel mix, and hourly application patterns.
- **4. Credit Risk Analysis:** Rule-based Application Risk Indicator Score (0–100) & Risk Tiers, rejection reason breakdown (`HC`, `LIMIT`, `SCO`, `VERIF`), yield pricing risk, and seller industry benchmarks.
- **5. SQL Analytics:** Interactive selector for all 20 mandatory SQL queries with SQL preview, business interpretation, automated Plotly charts, and CSV export.
- **6. Insights & Reports:** Dynamic findings synchronized with sidebar filters, actionable recommendations, and filtered CSV dataset downloads.

---

## Key Findings Summary

- **49,896** cleaned applications totaling **9.43B** in credit offered across **44,471** unique customers; **63.90%** approved, **17.34%** refused, **17.04%** canceled.
- **Consumer loans** achieve **85.71%** approval, whereas **Cash loans** convert at **42.85%** (**22.79%** refused, **34.28%** canceled) despite driving the highest average credit (**303,407**).
- **Repeat Application Frequency Risk:** Approval rate drops monotonically from **67.17%** (1 application) to **53.06%** (2 apps), **42.65%** (3–4 apps), and **33.82%** (5+ apps, **45.59%** refusal).
- **Top Rejection Drivers:** `HC` (**58.68%**), `LIMIT` (**20.58%**), and `SCO` (**13.12%**) explain **92.38%** of all refused applications.

See [reports/business_insights.md](reports/business_insights.md) for the full analytical report.

---

## Screenshots & Static Visuals

Generated EDA charts are stored in `reports/figures/`:
- `reports/figures/01_contract_status_distribution.png`
- `reports/figures/02_credit_and_application_distributions.png`
- `reports/figures/03_approval_rate_by_contract_type.png`
- `reports/figures/04_correlation_heatmap.png`

---

## Troubleshooting

- **MySQL Connection Error (Access Denied / Can't connect):** Verify MySQL80 service is running (`Get-Service MySQL80`), update `DB_PASSWORD` in `.env`, and re-run `.\.venv\Scripts\python.exe -m src.database`.
- **Offline / No MySQL Password Yet:** Set `ALLOW_SQLITE_FALLBACK=true` in `.env` and run `.\.venv\Scripts\python.exe -m src.database` to populate `data/processed/credit_risk_analysis.db` for local SQL analytics.
- **Windows Application Control Blocking `.exe` Scripts:** Run tools via the virtual environment Python executable (`.\.venv\Scripts\python.exe -m streamlit run app.py`, `.\.venv\Scripts\python.exe -m pytest -v`) instead of `.venv\Scripts\*.exe` wrappers.
