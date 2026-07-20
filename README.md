# InsightIQ

A small analytics dashboard I built to pull business/sales data into one place, visualize it, and let you ask questions about it in plain English instead of writing SQL every time.

Basically it does three things: cleans and loads raw sales data into a database, shows it on a dashboard with the usual charts (revenue trend, category/region breakdown, top products), and uses an LLM on top so you can type a question like "which region did best in March" and get an answer without touching SQL yourself.

## How it's put together

Data starts as a CSV (`generate_data.py` creates a fake one for testing — in a real setup this would just be an export from wherever the sales data actually lives). `etl.py` reads that CSV, drops bad rows/duplicates, and loads it into a SQLite database.

From there:
- `kpis.py` has the actual math — revenue by month, by category, top products, etc. Both the API and the dashboard call this so the numbers always match.
- `api.py` is a FastAPI layer if you want to hit this from something other than the dashboard.
- `dashboard.py` is the actual Streamlit app — this is what you run to see everything.
- `insights.py` is where the Groq LLaMA calls happen. Two things it does: turns a plain English question into SQL and runs it, and writes a short summary paragraph based on the current KPIs (like what you'd say if someone asked "so how are we doing").
- `auto_report.py` reruns the pipeline and spits out a PDF — meant to be something you could schedule so a report shows up without anyone opening the dashboard.

## Running it

```
pip install -r requirements.txt
python generate_data.py
python etl.py
```

You'll need a Groq API key (free at console.groq.com) for the AI parts to work. Put it in a `.env` file:
```
GROQ_API_KEY=your_key_here
```

Then just run:
```
streamlit run dashboard.py
```

If you want the API separately:
```
uvicorn api:app --reload
```

And for the PDF report:
```
python auto_report.py
```

## Notes / things I'd add if I kept working on it

- Right now it only reads a CSV I generated. Would be more useful hooked up to an actual data source (API pull, or a real export).
- No login/auth on the API — fine for a demo, not for anything real.
- Could plug the KPI output into Power BI instead of building charts in Streamlit, if that's what a team already uses.
- The NL-to-SQL part trusts the LLM's SQL output as-is right now, which isn't great — should probably validate/sandbox that before running it against anything real.