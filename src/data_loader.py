"""Dataset loading utilities for CSV, JSON, Excel, and horizontally split loan datasets."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

DEFAULT_CSV_PATH = RAW_DATA_DIR / "Loan_data_1st_half.csv"
DEFAULT_JSON_PATH = RAW_DATA_DIR / "Loan_data_2nd_half.json"
DEFAULT_CLEANED_PATH = PROCESSED_DATA_DIR / "loan_data_cleaned.csv"


def load_single_file(file_path: str | Path, chunksize: int | None = None) -> pd.DataFrame:
    """Load a single dataset file (CSV, JSON, Excel, or Parquet) into a DataFrame."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        if chunksize and chunksize > 0:
            chunks = pd.read_csv(path, chunksize=chunksize, low_memory=False)
            return pd.concat(chunks, ignore_index=True)
        return pd.read_csv(path, low_memory=False)

    if suffix == ".json":
        with path.open("r", encoding="utf-8") as fh:
            payload = json.load(fh)
        if isinstance(payload, list):
            return pd.DataFrame(payload)
        if isinstance(payload, dict):
            return pd.DataFrame.from_dict(payload)
        raise ValueError(f"Unsupported JSON structure in {path}")

    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)

    if suffix == ".parquet":
        return pd.read_parquet(path)

    raise ValueError(f"Unsupported file format '{suffix}' for {path}")


def load_split_loan_dataset(
    csv_path: str | Path = DEFAULT_CSV_PATH,
    json_path: str | Path = DEFAULT_JSON_PATH,
    chunksize: int = 25000,
) -> pd.DataFrame:
    """Load and horizontally merge the 1st-half CSV and 2nd-half JSON loan files."""
    csv_file = Path(csv_path)
    json_file = Path(json_path)

    df_first = load_single_file(csv_file, chunksize=chunksize)
    df_second = load_single_file(json_file)

    if len(df_first) != len(df_second):
        raise ValueError(
            f"Row count mismatch between {csv_file.name} ({len(df_first)}) "
            f"and {json_file.name} ({len(df_second)})."
        )

    overlapping_cols = set(df_first.columns) & set(df_second.columns)
    if overlapping_cols:
        # Drop duplicate columns from second half only if identical; otherwise raise
        for col in sorted(overlapping_cols):
            if df_first[col].equals(df_second[col]):
                df_second = df_second.drop(columns=[col])
            else:
                raise ValueError(f"Conflicting overlapping column detected: {col}")

    merged_df = pd.concat(
        [df_first.reset_index(drop=True), df_second.reset_index(drop=True)],
        axis=1,
    )
    return merged_df


def load_raw_dataset(
    csv_path: str | Path = DEFAULT_CSV_PATH,
    json_path: str | Path | None = DEFAULT_JSON_PATH,
    chunksize: int = 25000,
) -> pd.DataFrame:
    """Auto-detect and load either the split CSV+JSON dataset or a single file."""
    csv_file = Path(csv_path)
    if json_path is not None and Path(json_path).exists():
        return load_split_loan_dataset(csv_file, json_path, chunksize=chunksize)
    return load_single_file(csv_file, chunksize=chunksize)


def inspect_dataset(df: pd.DataFrame, sample_rows: int = 5) -> dict[str, Any]:
    """Return structural metadata, data types, missingness, and sample records."""
    missing_counts = df.isna().sum()
    missing_pct = (missing_counts / max(len(df), 1) * 100).round(2)

    schema_df = pd.DataFrame(
        {
            "column_name": df.columns,
            "dtype": [str(dtype) for dtype in df.dtypes],
            "non_null_count": df.notna().sum().values,
            "missing_count": missing_counts.values,
            "missing_pct": missing_pct.values,
            "unique_values": [int(df[col].nunique(dropna=True)) for col in df.columns],
        }
    )

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "memory_mb": round(float(df.memory_usage(deep=True).sum()) / (1024 * 1024), 2),
        "duplicate_rows": int(df.duplicated().sum()),
        "schema": schema_df,
        "sample": df.head(sample_rows),
    }


if __name__ == "__main__":
    raw_df = load_raw_dataset()
    info = inspect_dataset(raw_df)
    print(f"Loaded dataset shape: {info['rows']} rows x {info['columns']} columns")
    print(f"Memory usage: {info['memory_mb']} MB | Exact duplicates: {info['duplicate_rows']}")
    print("\nColumn Summary:")
    print(info["schema"].to_string(index=False))
    print("\nSample Records:")
    print(info["sample"].head(3).to_string(index=False))
