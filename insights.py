"""
insights.py
-----------
The GenAI layer of the dashboard. Two capabilities, both callable from
the Streamlit app:

1. ask_question(nl_question)  -> converts a natural-language question
   into a SQL query against the `sales` table, runs it, and returns
   both the SQL and the result (this is the "Consultant Mindset" /
   self-service analytics feature -- a non-technical stakeholder can
   just type a question).

2. generate_executive_summary(kpi_dict) -> feeds computed KPIs to the
   LLM and asks it to write a short, decision-oriented narrative, the
   way a business analyst would summarize a dashboard in a meeting.

Uses the Groq API (same one used in your AI Product Manager Assistant
project) so you can reuse an existing API key.
"""

import os
import sqlite3
import json
from dotenv import load_dotenv

from groq import Groq
load_dotenv()

DB_PATH = "data/insightiq.db"
MODEL = "llama-3.3-70b-versatile"

client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

SCHEMA_DESCRIPTION = """
Table: sales
Columns:
  order_id TEXT, order_date DATE, category TEXT, product TEXT,
  region TEXT, unit_price REAL, quantity INTEGER, discount_pct REAL,
  revenue REAL, customer_segment TEXT, month TEXT (format 'YYYY-MM')
"""


def _run_sql(query: str):
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(query)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        return cols, rows
    finally:
        conn.close()


def ask_question(nl_question: str):
    """Convert a natural-language question into SQL, run it, return both."""
    prompt = f"""You are a SQL analyst. Given this schema:
{SCHEMA_DESCRIPTION}

Write a single valid SQLite query that answers the question below.
Return ONLY the raw SQL, no markdown fences, no explanation.

Question: {nl_question}
SQL:"""

    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    sql = resp.choices[0].message.content.strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()

    cols, rows = _run_sql(sql)
    return {"sql": sql, "columns": cols, "rows": rows}


def generate_executive_summary(kpis: dict) -> str:
    """Ask the LLM to write a short business-analyst-style summary."""
    prompt = f"""You are a senior business analyst preparing a 4-5 sentence
executive summary for leadership based on these KPIs (JSON):

{json.dumps(kpis, indent=2)}

Write it in a confident, consultant tone: highlight the strongest trend,
one risk or underperforming area, and one clear recommendation.
Do not restate every number -- pick what matters."""

    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
    )
    return resp.choices[0].message.content.strip()
