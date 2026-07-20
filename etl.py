"""
etl.py
------
Loads data/sales.csv into a SQLite database (data/insightiq.db).

This is the "Data Integration + Automation" piece of the JD:
- It's idempotent (safe to re-run / schedule via cron or `schedule`).
- It validates and cleans the incoming data before loading.
- In a real pipeline you'd point EXTRACT at an API/DB instead of a CSV
  and nothing downstream would need to change.
"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("data/insightiq.db")
CSV_PATH = Path("data/sales.csv")


def extract() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH, parse_dates=["order_date"])
    return df


def transform(df: pd.DataFrame) -> pd.DataFrame:
    # basic data-quality checks -> this is what "automation" scripts
    # actually spend most of their time doing
    before = len(df)
    df = df.dropna(subset=["order_id", "revenue", "order_date"])
    df = df[df["revenue"] >= 0]
    df = df.drop_duplicates(subset=["order_id"])
    after = len(df)
    print(f"Cleaned data: {before} -> {after} rows ({before - after} removed)")

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    return df


def load(df: pd.DataFrame) -> None:
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("sales", conn, if_exists="replace", index=False)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_category ON sales(category)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_region ON sales(region)")
    conn.commit()
    conn.close()
    print(f"Loaded {len(df)} rows into {DB_PATH}")


def run_pipeline():
    df = extract()
    df = transform(df)
    load(df)


if __name__ == "__main__":
    run_pipeline()
