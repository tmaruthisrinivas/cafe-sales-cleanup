"""Generate a deliberately MESSY sales export for a fictional cafe.
All data is synthetic (made up) - used only to demonstrate data cleaning.
"""
import random
import csv
from datetime import date, timedelta

random.seed(42)

PRODUCTS = {
    "Cappuccino": 4.20, "Latte": 4.50, "Espresso": 3.00, "Cinnamon Roll": 3.80,
    "Croissant": 3.50, "Blueberry Muffin": 3.60, "Iced Tea": 3.90, "Sandwich": 7.50,
}
CHANNELS = ["Store", "Online", "Wolt"]
TYPOS = {
    "Cappuccino": ["cappucino", "CAPPUCCINO", "Capuccino ", "cappuccino"],
    "Latte": ["latte", "LATTE", " Latte", "Lattee"],
    "Espresso": ["espresso", "Expresso", "ESPRESSO"],
    "Cinnamon Roll": ["cinnamon roll", "Cinnamon  Roll", "Cinamon Roll"],
    "Croissant": ["croissant", "Croisant", "CROISSANT "],
    "Blueberry Muffin": ["blueberry muffin", "Blueberry muffin", "Bluberry Muffin"],
    "Iced Tea": ["iced tea", "Ice Tea", "ICED TEA"],
    "Sandwich": ["sandwich", "Sandwhich", "SANDWICH"],
}

def messy_date(d):
    r = random.random()
    if r < 0.55:
        return d.strftime("%Y-%m-%d")
    if r < 0.80:
        return d.strftime("%d.%m.%Y")      # Finnish style
    if r < 0.93:
        return d.strftime("%m/%d/%Y")      # US style
    return d.strftime("%d %b %Y")

def messy_price(p):
    r = random.random()
    if r < 0.5:
        return f"{p:.2f}"
    if r < 0.8:
        return f"{p:.2f}".replace(".", ",")      # decimal comma
    if r < 0.95:
        return f"€{p:.2f}".replace(".", ",")
    return f"{p:.2f} EUR"

rows = []
start = date(2026, 6, 1)
order_id = 1000
for day in range(183):                           # Jun 1 - Nov 30
    d = start + timedelta(days=day)
    weekend = d.weekday() >= 5
    n_orders = random.randint(28, 45) + (8 if weekend else 0) + int(day / 15)
    for _ in range(n_orders):
        order_id += 1
        prod = random.choices(list(PRODUCTS), weights=[22, 20, 14, 9, 11, 8, 6, 10])[0]
        # seasonal: iced tea in summer, cinnamon roll in autumn
        if prod == "Iced Tea" and d.month >= 10 and random.random() < 0.6:
            prod = "Latte"
        qty = random.choices([1, 2, 3, 4], weights=[60, 25, 10, 5])[0]
        price = PRODUCTS[prod]
        name = prod
        if random.random() < 0.35:
            name = random.choice(TYPOS[prod])
        total = qty * price
        row = {
            "order_id": order_id,
            "order_date": messy_date(d),
            "product": name,
            "quantity": qty if random.random() > 0.015 else "",
            "unit_price": messy_price(price),
            "channel": random.choices(CHANNELS, weights=[60, 15, 25])[0],
        }
        if random.random() < 0.02:
            row["channel"] = row["channel"].lower()
        if random.random() < 0.01:
            row["channel"] = ""
        if random.random() < 0.012:
            row["quantity"] = -abs(qty)            # refunds
        rows.append(row)
        if random.random() < 0.02:                  # exact duplicate row
            rows.append(dict(row))

random.shuffle(rows)
with open("messy_sales_export.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"Wrote {len(rows)} messy rows")
