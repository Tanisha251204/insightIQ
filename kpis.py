"""
kpis.py
-------
Pure SQL/pandas KPI computations, shared by both the FastAPI backend
and the Streamlit dashboard so the numbers are always consistent.
"""

import sqlite3
import pandas as pd

DB_PATH = "data/insightiq.db"


def _load() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM sales", conn, parse_dates=["order_date"])
    conn.close()
    return df


def compute_kpis(region: str | None = None, category: str | None = None) -> dict:
    df = _load()
    if region and region != "All":
        df = df[df["region"] == region]
    if category and category != "All":
        df = df[df["category"] == category]

    total_revenue = float(df["revenue"].sum())
    total_orders = int(df["order_id"].nunique())
    avg_order_value = float(df["revenue"].mean()) if len(df) else 0.0

    by_month = (
        df.groupby("month")["revenue"].sum().sort_index().round(2).to_dict()
    )
    by_category = (
        df.groupby("category")["revenue"].sum().sort_values(ascending=False).round(2).to_dict()
    )
    by_region = (
        df.groupby("region")["revenue"].sum().sort_values(ascending=False).round(2).to_dict()
    )
    top_products = (
        df.groupby("product")["revenue"].sum().sort_values(ascending=False).head(5).round(2).to_dict()
    )

    return {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "avg_order_value": round(avg_order_value, 2),
        "revenue_by_month": by_month,
        "revenue_by_category": by_category,
        "revenue_by_region": by_region,
        "top_products": top_products,
    }
