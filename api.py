"""
api.py
------
FastAPI backend. Run with:  uvicorn api:app --reload

This is the "App/Web Application Development" piece of the JD -- a
REST API a frontend (or Power BI / another team) could consume.
Endpoints:
  GET  /kpis?region=&category=      -> dashboard KPIs
  POST /ask   {"question": "..."}   -> NL -> SQL -> answer
  GET  /summary?region=&category=   -> LLM executive summary
"""

from fastapi import FastAPI, Query
from pydantic import BaseModel

from kpis import compute_kpis
from insights import ask_question, generate_executive_summary

app = FastAPI(title="InsightIQ API")


class Question(BaseModel):
    question: str


@app.get("/kpis")
def get_kpis(region: str = "All", category: str = "All"):
    return compute_kpis(region=region, category=category)


@app.post("/ask")
def ask(payload: Question):
    return ask_question(payload.question)


@app.get("/summary")
def summary(region: str = "All", category: str = "All"):
    kpis = compute_kpis(region=region, category=category)
    text = generate_executive_summary(kpis)
    return {"summary": text}


@app.get("/health")
def health():
    return {"status": "ok"}
