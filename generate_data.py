"""
generate_data.py
-----------------
Creates a synthetic e-commerce sales dataset (data/sales.csv).
In a real company this file would be replaced by data pulled from an
ERP / CRM export, an API, or a data warehouse -- the rest of the
pipeline (etl.py, database.py, app.py) doesn't care where the CSV came
from, which is the point: it demonstrates a DATA INTEGRATION layer
that's decoupled from the source.
"""

import random
from datetime import datetime, timedelta

import pandas as pd

random.seed(42)

CATEGORIES = ["Electronics", "Apparel", "Home & Kitchen", "Sports", "Beauty", "Books"]
REGIONS = ["North", "South", "East", "West"]
PRODUCTS = {
    "Electronics": ["Wireless Earbuds", "Smartwatch", "Bluetooth Speaker", "Power Bank"],
    "Apparel": ["Cotton T-Shirt", "Denim Jacket", "Running Shoes", "Hoodie"],
    "Home & Kitchen": ["Air Fryer", "Blender", "Cookware Set", "Vacuum Cleaner"],
    "Sports": ["Yoga Mat", "Dumbbell Set", "Cricket Bat", "Football"],
    "Beauty": ["Face Serum", "Sunscreen", "Lipstick", "Hair Dryer"],
    "Books": ["Fiction Novel", "Self-Help Book", "Cookbook", "Biography"],
}

N_ROWS = 3000
start_date = datetime(2025, 1, 1)

rows = []
for i in range(N_ROWS):
    category = random.choice(CATEGORIES)
    product = random.choice(PRODUCTS[category])
    region = random.choice(REGIONS)
    date = start_date + timedelta(days=random.randint(0, 364))
    unit_price = round(random.uniform(150, 4500), 2)
    quantity = random.randint(1, 8)
    discount_pct = random.choice([0, 0, 0, 5, 10, 15, 20])
    revenue = round(unit_price * quantity * (1 - discount_pct / 100), 2)

    rows.append({
        "order_id": f"ORD{100000+i}",
        "order_date": date.strftime("%Y-%m-%d"),
        "category": category,
        "product": product,
        "region": region,
        "unit_price": unit_price,
        "quantity": quantity,
        "discount_pct": discount_pct,
        "revenue": revenue,
        "customer_segment": random.choice(["New", "Returning", "VIP"]),
    })

df = pd.DataFrame(rows)
df.to_csv("data/sales.csv", index=False)
print(f"Generated data/sales.csv with {len(df)} rows")
