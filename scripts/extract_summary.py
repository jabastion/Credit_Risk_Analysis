"""Extract exact EDA, risk, and SQL metrics and execute notebooks using nbclient."""

from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".cache" / "matplotlib"))

import nbformat
from nbclient import NotebookClient

from src.credit_risk_analysis import (
    analyze_reject_reasons,
    analyze_repeat_client_history,
    analyze_segment_risk,
    enrich_risk_indicators,
)
from src.data_cleaning import run_cleaning_pipeline
from src.eda_analysis import (
    compute_bivariate_status_breakdown,
    compute_overview_kpis,
    generate_static_eda_plots,
)
from src.sql_queries import run_predefined_query


def execute_notebook(path: Path) -> None:
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, timeout=180, kernel_name="python3", resources={"metadata": {"path": str(path.parent)}})
    client.execute()
    nbformat.write(nb, path)
    print(f"Executed notebook: {path}")


def main() -> None:
    df, report = run_cleaning_pipeline(save_output=True)
    df = enrich_risk_indicators(df)

    print("KPIS:", compute_overview_kpis(df))
    print("\nCONTRACT TYPE:\n", compute_bivariate_status_breakdown(df, "NAME_CONTRACT_TYPE").to_string(index=False))
    print("\nCLIENT TYPE:\n", compute_bivariate_status_breakdown(df, "NAME_CLIENT_TYPE").to_string(index=False))
    print("\nYIELD RISK:\n", analyze_segment_risk(df, "NAME_YIELD_GROUP").to_string(index=False))
    print("\nSELLER INDUSTRY RISK:\n", analyze_segment_risk(df, "NAME_SELLER_INDUSTRY").to_string(index=False))
    print("\nREJECT REASONS:\n", analyze_reject_reasons(df).to_string(index=False))
    print("\nREPEAT CLIENTS:\n", analyze_repeat_client_history(df).to_string(index=False))

    for qid in [6, 7, 8, 9, 10, 13, 14, 15, 16, 17, 18, 19, 20]:
        res, meta, _ = run_predefined_query(qid)
        print(f"\n--- {meta['title']} ---")
        print(res.to_string(index=False))

    saved_plots = generate_static_eda_plots(df, PROJECT_ROOT / "reports" / "figures")
    print("\nGenerated static plots:", [str(p) for p in saved_plots])


if __name__ == "__main__":
    main()
