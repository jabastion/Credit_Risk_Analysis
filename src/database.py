"""MySQL (using mysql-connector-python) with optional local SQLite fallback for database integration."""

from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import mysql.connector
import numpy as np
import pandas as pd
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"
SQLITE_FALLBACK_PATH = PROJECT_ROOT / "data" / "processed" / "credit_risk_analysis.db"

load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class DBConfig:
    """Database configuration loaded strictly from environment variables."""

    host: str = os.getenv("DB_HOST", "127.0.0.1")
    port: int = int(os.getenv("DB_PORT", "3306"))
    user: str = os.getenv("DB_USER", "root")
    password: str = os.getenv("DB_PASSWORD", "")
    database: str = os.getenv("DB_NAME", "credit_risk_analysis")
    allow_sqlite_fallback: bool = os.getenv("ALLOW_SQLITE_FALLBACK", "false").lower() == "true"

    @classmethod
    def from_env(cls) -> "DBConfig":
        load_dotenv(PROJECT_ROOT / ".env", override=True)
        return cls(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "credit_risk_analysis"),
            allow_sqlite_fallback=os.getenv("ALLOW_SQLITE_FALLBACK", "false").lower() == "true",
        )


def get_mysql_connection(
    config: DBConfig | None = None,
    include_db: bool = True,
    connect_timeout: int = 5,
):
    """Create and return a mysql.connector connection."""
    cfg = config or DBConfig.from_env()
    kwargs: dict[str, Any] = {
        "host": cfg.host,
        "port": cfg.port,
        "user": cfg.user,
        "password": cfg.password,
        "charset": "utf8mb4",
        "connection_timeout": connect_timeout,
    }
    if include_db:
        kwargs["database"] = cfg.database
    return mysql.connector.connect(**kwargs)


def test_mysql_connection(config: DBConfig | None = None) -> tuple[bool, str]:
    """Verify MySQL connectivity without exposing credentials."""
    cfg = config or DBConfig.from_env()
    try:
        conn = get_mysql_connection(cfg, include_db=False, connect_timeout=3)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            cursor.close()
        finally:
            conn.close()
        return True, f"Connected to MySQL {version} at {cfg.host}:{cfg.port}"
    except Exception as exc:
        return False, f"MySQL connection failed: {exc}"


def create_database_and_schema(config: DBConfig | None = None) -> str:
    """Create the credit_risk_analysis database and loan_data table in MySQL."""
    cfg = config or DBConfig.from_env()
    conn = get_mysql_connection(cfg, include_db=False)
    try:
        cursor = conn.cursor()
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{cfg.database}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        conn.commit()
        cursor.close()
    finally:
        conn.close()

    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    statements = []
    for raw_stmt in schema_sql.split(";"):
        lines = [
            line for line in raw_stmt.splitlines()
            if line.strip() and not line.strip().startswith("--")
        ]
        stmt = "\n".join(lines).strip()
        if not stmt:
            continue
        upper = stmt.upper()
        if upper.startswith("CREATE DATABASE") or upper.startswith("USE "):
            continue
        statements.append(stmt)

    db_conn = get_mysql_connection(cfg, include_db=True)
    try:
        cursor = db_conn.cursor()
        for stmt in statements:
            cursor.execute(stmt)
        db_conn.commit()
        cursor.close()
    finally:
        db_conn.close()

    return f"Database `{cfg.database}` and table `loan_data` initialized successfully."


def _prepare_records_for_sql(df: pd.DataFrame) -> pd.DataFrame:
    """Convert pandas NA/NaN values cleanly to Python None for SQL insertion."""
    prepared = df.copy()
    prepared = prepared.replace({np.nan: None, pd.NA: None})
    for col in prepared.columns:
        if str(prepared[col].dtype) == "Int64":
            prepared[col] = prepared[col].astype(object).where(prepared[col].notna(), None)
    return prepared


def bulk_insert_loan_data(
    df: pd.DataFrame,
    config: DBConfig | None = None,
    chunksize: int = 2500,
    truncate_first: bool = True,
) -> int:
    """Bulk-insert cleaned loan records into MySQL `loan_data` using executemany batches."""
    cfg = config or DBConfig.from_env()
    prepared = _prepare_records_for_sql(df)
    columns = list(prepared.columns)
    col_list = ", ".join(f"`{col}`" for col in columns)
    placeholders = ", ".join(["%s"] * len(columns))
    insert_sql = f"INSERT INTO loan_data ({col_list}) VALUES ({placeholders})"

    conn = get_mysql_connection(cfg, include_db=True)
    total_inserted = 0
    try:
        cursor = conn.cursor()
        if truncate_first:
            cursor.execute("TRUNCATE TABLE loan_data")
            conn.commit()

        rows = [
            tuple(None if pd.isna(v) else (v.item() if hasattr(v, "item") else v) for v in row)
            for row in prepared.itertuples(index=False, name=None)
        ]

        for start in range(0, len(rows), chunksize):
            batch = rows[start : start + chunksize]
            cursor.executemany(insert_sql, batch)
            conn.commit()
            total_inserted += len(batch)
        cursor.close()
    finally:
        conn.close()

    return total_inserted


def sync_sqlite_fallback(df: pd.DataFrame, db_path: Path = SQLITE_FALLBACK_PATH) -> int:
    """Populate a local SQLite mirror of `loan_data` with APPLICATION_ID for offline testing."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    prepared = _prepare_records_for_sql(df)
    prepared.insert(0, "APPLICATION_ID", range(1, len(prepared) + 1))

    with sqlite3.connect(db_path) as conn:
        prepared.to_sql("loan_data", conn, if_exists="replace", index=False, chunksize=2500)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_contract_status ON loan_data(NAME_CONTRACT_STATUS)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_contract_type ON loan_data(NAME_CONTRACT_TYPE)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_client_type ON loan_data(NAME_CLIENT_TYPE)")
    return len(prepared)


def execute_sql_query(sql: str, config: DBConfig | None = None) -> tuple[pd.DataFrame, str]:
    """Execute a SQL query against MySQL (or SQLite fallback when configured) and return (DataFrame, backend)."""
    cfg = config or DBConfig.from_env()
    ok, _ = test_mysql_connection(cfg)
    if ok:
        conn = get_mysql_connection(cfg, include_db=True)
        try:
            cursor = conn.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            cols = [desc[0] for desc in cursor.description] if cursor.description else []
            cursor.close()
        finally:
            conn.close()
        return pd.DataFrame(rows, columns=cols), "mysql"

    if cfg.allow_sqlite_fallback and SQLITE_FALLBACK_PATH.exists():
        with sqlite3.connect(SQLITE_FALLBACK_PATH) as conn:
            result_df = pd.read_sql_query(sql, conn)
        return result_df, "sqlite"

    raise ConnectionError(
        "Could not connect to MySQL. Check your .env credentials (DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME) "
        "or set ALLOW_SQLITE_FALLBACK=true after generating the local database."
    )


def get_table_row_count(config: DBConfig | None = None) -> tuple[int, str]:
    """Return total rows currently stored in `loan_data`."""
    df, backend = execute_sql_query("SELECT COUNT(*) AS cnt FROM loan_data", config=config)
    return int(df["cnt"].iloc[0]), backend


if __name__ == "__main__":
    from src.data_cleaning import run_cleaning_pipeline

    cfg = DBConfig.from_env()
    ok, msg = test_mysql_connection(cfg)
    print(msg)
    cleaned_df, _ = run_cleaning_pipeline(save_output=True)
    if ok:
        print(create_database_and_schema(cfg))
        inserted = bulk_insert_loan_data(cleaned_df, config=cfg)
        print(f"Inserted {inserted} rows into MySQL `{cfg.database}.loan_data`.")
    else:
        print("Skipping MySQL import because connection failed. Check .env credentials.")
        if cfg.allow_sqlite_fallback:
            count = sync_sqlite_fallback(cleaned_df)
            print(f"Populated SQLite fallback with {count} rows at {SQLITE_FALLBACK_PATH}.")
