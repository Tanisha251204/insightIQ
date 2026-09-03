# InsightIQ

A small analytics dashboard that pulls business/sales data into one place, visualizes it, and lets you ask questions about it in plain English instead of writing SQL every time.

It does three things: cleans and loads raw sales data into a database, shows it on a dashboard with the usual charts (revenue trend, category/region breakdown, top products), and uses an LLM on top so you can type a question like "which region did best in March" and get an answer without touching SQL yourself.

## Demo

Live app: https://insightiq-wjpbuydepy8r3ypg8ab7ta.streamlit.app/

## Dashboard

<img width="1904" height="686" alt="image" src="https://github.com/user-attachments/assets/af754670-4380-4f14-ad9c-7ac3d884b890" />

<img width="1593" height="471" alt="image" src="https://github.com/user-attachments/assets/ee3ba8a5-ba3c-471e-8b35-b099adc02e32" />


## How it's put together

Data starts as a CSV (`generate_data.py` creates a fake one for testing — in a real setup this would just be an export from wherever the sales data actually lives). `etl.py` reads that CSV, drops bad rows/duplicates, and loads it into a SQLite database.

From there:

- **`kpis.py`** has the actual math — revenue by month, by category, top products, etc. Both the API and the dashboard call this so the numbers always match.
- **`api.py`** is a FastAPI layer if you want to hit this from something other than the dashboard.
- **`dashboard.py`** is the actual Streamlit app — this is what you run to see everything.
- **`insights.py`** is where the Groq LLaMA calls happen. Two things it does: turns a plain English question into SQL and runs it, and writes a short summary paragraph based on the current KPIs (like what you'd say if someone asked "so how are we doing").
- **`auto_report.py`** reruns the pipeline and spits out a PDF — meant to be something you could schedule so a report shows up without anyone opening the dashboard.

## Running it

```bash
pip install -r requirements.txt
python generate_data.py
python etl.py
```

You'll need a Groq API key (free at [console.groq.com](https://console.groq.com)) for the AI parts to work. Put it in a `.env` file:

```
GROQ_API_KEY=your_key_here
```

Then just run:

```bash
streamlit run dashboard.py
```

If you want the API separately:

```bash
uvicorn api:app --reload
```

And for the PDF report:

```bash
python auto_report.py
```

## Notes / things I'd add if I kept working on it

- Right now it only reads a CSV I generated. Would be more useful hooked up to an actual data source (API pull, or a real export).
- No login/auth on the API — fine for a demo, not for anything real.
- Could plug the KPI output into Power BI instead of building charts in Streamlit, if that's what a team already uses.
- The NL-to-SQL part trusts the LLM's SQL output as-is right now, which isn't great — should probably validate/sandbox that before running it against anything real.
