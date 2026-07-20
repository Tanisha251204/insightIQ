"""
dashboard.py
------------
Run with:  streamlit run dashboard.py

This is the visual analytics layer -- functionally the same job a
Power BI / Tableau dashboard does (KPI cards, filters, trend charts,
breakdowns), built in Python so it plugs directly into the GenAI layer
(insights.py) for natural-language Q&A and auto-written summaries.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from kpis import compute_kpis, _load
from insights import ask_question, generate_executive_summary

st.set_page_config(page_title="InsightIQ | AI Business Analytics", layout="wide")

st.title("📊 InsightIQ — AI-Powered Business Analytics Dashboard")
st.caption("Sales performance dashboard with GenAI-driven Q&A and executive summaries")

df_all = _load()

# ---- Sidebar filters ----
with st.sidebar:
    st.header("Filters")
    region = st.selectbox("Region", ["All"] + sorted(df_all["region"].unique().tolist()))
    category = st.selectbox("Category", ["All"] + sorted(df_all["category"].unique().tolist()))

kpis = compute_kpis(region=region, category=category)

# ---- KPI cards ----
c1, c2, c3 = st.columns(3)
c1.metric("Total Revenue", f"₹{kpis['total_revenue']:,.0f}")
c2.metric("Total Orders", f"{kpis['total_orders']:,}")
c3.metric("Avg Order Value", f"₹{kpis['avg_order_value']:,.0f}")

st.divider()

# ---- Charts ----
col1, col2 = st.columns(2)

with col1:
    month_df = pd.DataFrame(
        list(kpis["revenue_by_month"].items()), columns=["Month", "Revenue"]
    ).sort_values("Month")
    fig1 = px.line(month_df, x="Month", y="Revenue", markers=True, title="Revenue Trend by Month")
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    cat_df = pd.DataFrame(
        list(kpis["revenue_by_category"].items()), columns=["Category", "Revenue"]
    )
    fig2 = px.bar(cat_df, x="Category", y="Revenue", title="Revenue by Category", color="Category")
    st.plotly_chart(fig2, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    region_df = pd.DataFrame(
        list(kpis["revenue_by_region"].items()), columns=["Region", "Revenue"]
    )
    fig3 = px.pie(region_df, names="Region", values="Revenue", title="Revenue Share by Region")
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    top_df = pd.DataFrame(
        list(kpis["top_products"].items()), columns=["Product", "Revenue"]
    ).sort_values("Revenue")
    fig4 = px.bar(top_df, x="Revenue", y="Product", orientation="h", title="Top 5 Products by Revenue")
    st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ---- GenAI: Executive Summary ----
st.subheader("🤖 AI Executive Summary")
if st.button("Generate Executive Summary"):
    with st.spinner("Analyzing KPIs..."):
        summary = generate_executive_summary(kpis)
    st.info(summary)

st.divider()

# ---- GenAI: Ask a question ----
st.subheader("💬 Ask InsightIQ (Natural Language → SQL)")
question = st.text_input("e.g. 'Which region had the highest revenue in March 2025?'")
if question:
    with st.spinner("Thinking..."):
        result = ask_question(question)
    st.code(result["sql"], language="sql")
    st.dataframe(pd.DataFrame(result["rows"], columns=result["columns"]))
