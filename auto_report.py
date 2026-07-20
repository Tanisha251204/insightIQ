"""
auto_report.py
---------------
Demonstrates the "Automation" line of the JD: a script that can be
scheduled (cron / Task Scheduler / `schedule` lib) to refresh the
pipeline and produce a PDF report unattended -- no human has to open
the dashboard for leadership to get an update.

Run once manually with:  python auto_report.py
Or schedule daily with the `schedule` library (see __main__).
"""

import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from etl import run_pipeline
from kpis import compute_kpis
from insights import generate_executive_summary


def build_report():
    run_pipeline()  # refresh data (re-run ETL)
    kpis = compute_kpis()
    summary = generate_executive_summary(kpis)

    filename = f"data/report_{datetime.date.today()}.pdf"
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, height - 50, "InsightIQ — Daily Business Report")
    c.setFont("Helvetica", 10)
    c.drawString(40, height - 70, f"Generated: {datetime.date.today()}")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, height - 110, "Key Metrics")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 130, f"Total Revenue: Rs. {kpis['total_revenue']:,.0f}")
    c.drawString(40, height - 148, f"Total Orders: {kpis['total_orders']:,}")
    c.drawString(40, height - 166, f"Avg Order Value: Rs. {kpis['avg_order_value']:,.0f}")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, height - 200, "AI Executive Summary")
    c.setFont("Helvetica", 10)
    text_obj = c.beginText(40, height - 220)
    text_obj.setLeading(14)
    for line in _wrap(summary, 95):
        text_obj.textLine(line)
    c.drawText(text_obj)

    c.save()
    print(f"Report written to {filename}")


def _wrap(text, width):
    import textwrap
    return textwrap.wrap(text, width)


if __name__ == "__main__":
    build_report()

    # Uncomment to run daily at 8am automatically:
    # import schedule, time
    # schedule.every().day.at("08:00").do(build_report)
    # while True:
    #     schedule.run_pending()
    #     time.sleep(60)
