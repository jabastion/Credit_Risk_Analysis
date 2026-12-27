"""Registry of all 20 mandatory analytical SQL queries with metadata and chart hints."""

from __future__ import annotations

from typing import Any

import pandas as pd

from src.database import DBConfig, execute_sql_query

SQL_QUERIES: list[dict[str, Any]] = [
    {
        "id": 1,
        "category": "Basic Queries",
        "title": "Q1. Retrieve All Records from loan_data",
        "description": "Retrieves records from the cleaned loan_data table (previewed to 500 rows in UI for responsiveness).",
        "business_interpretation": "Provides raw record-level visibility into customer applications, requested amounts, contract terms, and approval decisions.",
        "sql": "SELECT * FROM loan_data;",
        "preview_limit": 500,
        "chart": None,
    },
    {
        "id": 2,
        "category": "Basic Queries",
        "title": "Q2. Loan Applications with Contract Type & Status",
        "description": "Displays each loan application alongside its contract type, status, requested amount, and granted credit.",
        "business_interpretation": "Helps analysts quickly audit which loan products (Cash, Consumer, Revolving) are getting approved, refused, or canceled.",
        "sql": (
            "SELECT APPLICATION_ID, SK_ID_CURR, NAME_CONTRACT_TYPE, NAME_CONTRACT_STATUS, "
            "AMT_APPLICATION, AMT_CREDIT\nFROM loan_data;"
        ),
        "preview_limit": 500,
        "chart": None,
    },
    {
        "id": 3,
        "category": "Basic Queries",
        "title": "Q3. Approved Loan Applications",
        "description": "Filters all applications where NAME_CONTRACT_STATUS is 'Approved'.",
        "business_interpretation": "Isolates successful credit originations for portfolio sizing, underwriting validation, and approved-book analysis.",
        "sql": "SELECT * FROM loan_data\nWHERE NAME_CONTRACT_STATUS = 'Approved';",
        "preview_limit": 500,
        "chart": None,
    },
    {
        "id": 4,
        "category": "Basic Queries",
        "title": "Q4. Refused Loan Applications",
        "description": "Filters all applications where NAME_CONTRACT_STATUS is 'Refused'.",
        "business_interpretation": "Highlights declined credit demand and pairs with CODE_REJECT_REASON to diagnose why applicants fail underwriting.",
        "sql": "SELECT * FROM loan_data\nWHERE NAME_CONTRACT_STATUS = 'Refused';",
        "preview_limit": 500,
        "chart": None,
    },
    {
        "id": 5,
        "category": "Basic Queries",
        "title": "Q5. Repeater Client Applications",
        "description": "Retrieves all applications submitted by returning customers ('Repeater' client type).",
        "business_interpretation": "Repeat borrowers represent the largest share of credit demand; tracking them separately reveals loyalty and repeat-borrowing risk.",
        "sql": "SELECT * FROM loan_data\nWHERE NAME_CLIENT_TYPE = 'Repeater';",
        "preview_limit": 500,
        "chart": None,
    },
    {
        "id": 6,
        "category": "Aggregation Queries",
        "title": "Q6. Total Number of Loan Applications",
        "description": "Calculates the total count of cleaned loan application records in loan_data.",
        "business_interpretation": "Establishes the exact baseline volume of applications in the portfolio.",
        "sql": "SELECT COUNT(*) AS total_loan_applications\nFROM loan_data;",
        "preview_limit": None,
        "chart": None,
    },
    {
        "id": 7,
        "category": "Aggregation Queries",
        "title": "Q7. Total Credit Amount Across All Applications",
        "description": "Sums AMT_CREDIT across every loan application record.",
        "business_interpretation": "Measures total gross credit exposure requested/offered across the entire application pipeline.",
        "sql": "SELECT ROUND(SUM(AMT_CREDIT), 2) AS total_credit_amount\nFROM loan_data;",
        "preview_limit": None,
        "chart": None,
    },
    {
        "id": 8,
        "category": "Aggregation Queries",
        "title": "Q8. Average Loan Application Amount",
        "description": "Calculates the mean AMT_APPLICATION requested by applicants.",
        "business_interpretation": "Establishes the typical ticket size requested by borrowers prior to underwriting adjustments.",
        "sql": "SELECT ROUND(AVG(AMT_APPLICATION), 2) AS avg_loan_application_amount\nFROM loan_data;",
        "preview_limit": None,
        "chart": None,
    },
    {
        "id": 9,
        "category": "Aggregation Queries",
        "title": "Q9. Application Count by Contract Status",
        "description": "Counts applications and percentage share across Approved, Refused, Canceled, and Unused offer.",
        "business_interpretation": "Shows overall underwriting conversion rate alongside refusal and cancellation leakage.",
        "sql": (
            "SELECT NAME_CONTRACT_STATUS,\n"
            "       COUNT(*) AS application_count,\n"
            "       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM loan_data), 2) AS percentage_share\n"
            "FROM loan_data\n"
            "GROUP BY NAME_CONTRACT_STATUS\n"
            "ORDER BY application_count DESC;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_CONTRACT_STATUS", "y": "application_count", "title": "Applications by Contract Status"},
    },
    {
        "id": 10,
        "category": "Aggregation Queries",
        "title": "Q10. Average Annuity Amount by Contract Type",
        "description": "Computes the mean periodic annuity payment (AMT_ANNUITY) for each contract type.",
        "business_interpretation": "Compares monthly/periodic repayment burden across Cash, Consumer, and Revolving loans.",
        "sql": (
            "SELECT NAME_CONTRACT_TYPE,\n"
            "       COUNT(AMT_ANNUITY) AS valid_annuity_count,\n"
            "       ROUND(AVG(AMT_ANNUITY), 2) AS avg_annuity_amount\n"
            "FROM loan_data\n"
            "GROUP BY NAME_CONTRACT_TYPE\n"
            "ORDER BY avg_annuity_amount DESC;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_CONTRACT_TYPE", "y": "avg_annuity_amount", "title": "Average Annuity by Contract Type"},
    },
    {
        "id": 11,
        "category": "Filtered & Segmentation Queries",
        "title": "Q11. High Credit Applications (AMT_CREDIT > 500,000)",
        "description": "Retrieves applications where granted/offered credit exceeds 500,000, sorted descending.",
        "business_interpretation": "Identifies large-ticket exposures requiring stricter underwriting scrutiny and concentration monitoring.",
        "sql": (
            "SELECT APPLICATION_ID, SK_ID_CURR, NAME_CONTRACT_TYPE, NAME_CONTRACT_STATUS,\n"
            "       NAME_CLIENT_TYPE, AMT_APPLICATION, AMT_CREDIT, AMT_ANNUITY\n"
            "FROM loan_data\n"
            "WHERE AMT_CREDIT > 500000\n"
            "ORDER BY AMT_CREDIT DESC;"
        ),
        "preview_limit": 500,
        "chart": None,
    },
    {
        "id": 12,
        "category": "Filtered & Segmentation Queries",
        "title": "Q12. High Down Payment Applications (AMT_DOWN_PAYMENT > 50,000)",
        "description": "Finds applications where the customer provided a down payment above 50,000.",
        "business_interpretation": "Large down payments signal high-value goods financing and stronger borrower skin-in-the-game.",
        "sql": (
            "SELECT APPLICATION_ID, SK_ID_CURR, NAME_CONTRACT_TYPE, NAME_CONTRACT_STATUS,\n"
            "       AMT_GOODS_PRICE, AMT_DOWN_PAYMENT, RATE_DOWN_PAYMENT, AMT_CREDIT\n"
            "FROM loan_data\n"
            "WHERE AMT_DOWN_PAYMENT > 50000\n"
            "ORDER BY AMT_DOWN_PAYMENT DESC;"
        ),
        "preview_limit": 500,
        "chart": None,
    },
    {
        "id": 13,
        "category": "Filtered & Segmentation Queries",
        "title": "Q13. Application Count by Client Type",
        "description": "Aggregates application volume and share across Repeater, New, Refreshed, and XNA clients.",
        "business_interpretation": "Quantifies customer acquisition vs. retention mix across the lending funnel.",
        "sql": (
            "SELECT NAME_CLIENT_TYPE,\n"
            "       COUNT(*) AS application_count,\n"
            "       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM loan_data), 2) AS percentage_share\n"
            "FROM loan_data\n"
            "GROUP BY NAME_CLIENT_TYPE\n"
            "ORDER BY application_count DESC;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_CLIENT_TYPE", "y": "application_count", "title": "Applications by Client Type"},
    },
    {
        "id": 14,
        "category": "Filtered & Segmentation Queries",
        "title": "Q14. Average Credit Amount by Contract Status",
        "description": "Calculates average and total credit amounts grouped by NAME_CONTRACT_STATUS.",
        "business_interpretation": "Reveals whether larger credit requests face higher refusal rates compared to approved loans.",
        "sql": (
            "SELECT NAME_CONTRACT_STATUS,\n"
            "       COUNT(*) AS application_count,\n"
            "       ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount,\n"
            "       ROUND(SUM(AMT_CREDIT), 2) AS total_credit_amount\n"
            "FROM loan_data\n"
            "GROUP BY NAME_CONTRACT_STATUS\n"
            "ORDER BY avg_credit_amount DESC;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_CONTRACT_STATUS", "y": "avg_credit_amount", "title": "Average Credit Amount by Contract Status"},
    },
    {
        "id": 15,
        "category": "Filtered & Segmentation Queries",
        "title": "Q15. Top 5 Product Combinations by Application Volume",
        "description": "Ranks the top 5 PRODUCT_COMBINATION offerings by number of applications.",
        "business_interpretation": "Identifies the institution's highest-demand product configurations and their average credit sizes.",
        "sql": (
            "SELECT PRODUCT_COMBINATION,\n"
            "       COUNT(*) AS application_count,\n"
            "       ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount\n"
            "FROM loan_data\n"
            "GROUP BY PRODUCT_COMBINATION\n"
            "ORDER BY application_count DESC\n"
            "LIMIT 5;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "PRODUCT_COMBINATION", "y": "application_count", "title": "Top 5 Product Combinations by Volume"},
    },
    {
        "id": 16,
        "category": "Financial Tracking Queries",
        "title": "Q16. Total Credit Amount: Approved vs Refused",
        "description": "Compares total and average credit amounts separately for Approved and Refused applications.",
        "business_interpretation": "Directly quantifies credit demand accepted onto the balance sheet versus demand rejected due to risk.",
        "sql": (
            "SELECT NAME_CONTRACT_STATUS,\n"
            "       COUNT(*) AS application_count,\n"
            "       ROUND(SUM(AMT_CREDIT), 2) AS total_credit_amount,\n"
            "       ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount\n"
            "FROM loan_data\n"
            "WHERE NAME_CONTRACT_STATUS IN ('Approved', 'Refused')\n"
            "GROUP BY NAME_CONTRACT_STATUS\n"
            "ORDER BY total_credit_amount DESC;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_CONTRACT_STATUS", "y": "total_credit_amount", "title": "Total Credit Amount: Approved vs Refused"},
    },
    {
        "id": 17,
        "category": "Financial Tracking Queries",
        "title": "Q17. Top 3 Contract Types by Average Credit Amount",
        "description": "Identifies the top 3 contract types with the highest average AMT_CREDIT.",
        "business_interpretation": "Shows which loan structures carry the largest per-contract credit exposure.",
        "sql": (
            "SELECT NAME_CONTRACT_TYPE,\n"
            "       COUNT(*) AS application_count,\n"
            "       ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount\n"
            "FROM loan_data\n"
            "GROUP BY NAME_CONTRACT_TYPE\n"
            "ORDER BY avg_credit_amount DESC\n"
            "LIMIT 3;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_CONTRACT_TYPE", "y": "avg_credit_amount", "title": "Top 3 Contract Types by Avg Credit"},
    },
    {
        "id": 18,
        "category": "Financial Tracking Queries",
        "title": "Q18. Total Application Amount by Payment Type",
        "description": "Sums AMT_APPLICATION across each payment method (NAME_PAYMENT_TYPE).",
        "business_interpretation": "Tracks channel payment preferences and highlights where XNA/unassigned payment methods cluster.",
        "sql": (
            "SELECT NAME_PAYMENT_TYPE,\n"
            "       COUNT(*) AS application_count,\n"
            "       ROUND(SUM(AMT_APPLICATION), 2) AS total_application_amount,\n"
            "       ROUND(AVG(AMT_APPLICATION), 2) AS avg_application_amount\n"
            "FROM loan_data\n"
            "GROUP BY NAME_PAYMENT_TYPE\n"
            "ORDER BY total_application_amount DESC;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_PAYMENT_TYPE", "y": "total_application_amount", "title": "Total Application Amount by Payment Type"},
    },
    {
        "id": 19,
        "category": "Financial Tracking Queries",
        "title": "Q19. Top 5 Seller Industries by Total Credit Amount",
        "description": "Ranks the top 5 seller industries (NAME_SELLER_INDUSTRY) by aggregate credit volume.",
        "business_interpretation": "Measures partner-industry concentration risk and identifies top merchant verticals driving credit volume.",
        "sql": (
            "SELECT NAME_SELLER_INDUSTRY,\n"
            "       COUNT(*) AS application_count,\n"
            "       ROUND(SUM(AMT_CREDIT), 2) AS total_credit_amount,\n"
            "       ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount\n"
            "FROM loan_data\n"
            "GROUP BY NAME_SELLER_INDUSTRY\n"
            "ORDER BY total_credit_amount DESC\n"
            "LIMIT 5;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_SELLER_INDUSTRY", "y": "total_credit_amount", "title": "Top 5 Seller Industries by Total Credit"},
    },
    {
        "id": 20,
        "category": "Financial Tracking Queries",
        "title": "Q20. Approval Percentage by Contract Type",
        "description": "Calculates approval rate (%) for each NAME_CONTRACT_TYPE.",
        "business_interpretation": "Benchmarks underwriting acceptance across Consumer, Cash, and Revolving loan products.",
        "sql": (
            "SELECT NAME_CONTRACT_TYPE,\n"
            "       COUNT(*) AS total_applications,\n"
            "       SUM(CASE WHEN NAME_CONTRACT_STATUS = 'Approved' THEN 1 ELSE 0 END) AS approved_applications,\n"
            "       ROUND(SUM(CASE WHEN NAME_CONTRACT_STATUS = 'Approved' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS approval_percentage\n"
            "FROM loan_data\n"
            "GROUP BY NAME_CONTRACT_TYPE\n"
            "ORDER BY approval_percentage DESC;"
        ),
        "preview_limit": None,
        "chart": {"type": "bar", "x": "NAME_CONTRACT_TYPE", "y": "approval_percentage", "title": "Approval Percentage (%) by Contract Type"},
    },
]


def get_query_by_id(query_id: int) -> dict[str, Any]:
    """Return metadata and SQL for a specific query ID (1-20)."""
    for item in SQL_QUERIES:
        if item["id"] == query_id:
            return item
    raise KeyError(f"SQL query ID {query_id} not found.")


def run_predefined_query(
    query_id: int,
    config: DBConfig | None = None,
    apply_preview_limit: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any], str]:
    """Execute one of the 20 predefined SQL queries and return (df, metadata, backend)."""
    meta = get_query_by_id(query_id)
    sql = meta["sql"]
    limit = meta.get("preview_limit")
    if apply_preview_limit and limit:
        sql = sql.rstrip().rstrip(";") + f"\nLIMIT {int(limit)};"
    df, backend = execute_sql_query(sql, config=config)
    return df, meta, backend
