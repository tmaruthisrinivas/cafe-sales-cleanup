"""Clean the messy cafe export, log every fix, and build summary tables + dashboard data."""
import json
import re
import difflib
import pandas as pd

RAW = "messy_sales_export.csv"
CANON = ["Cappuccino", "Latte", "Espresso", "Cinnamon Roll", "Croissant",
         "Blueberry Muffin", "Iced Tea", "Sandwich"]
log = []

df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
log.append(("Rows in raw file", len(df)))

# 1. Exact duplicates (same order_id exported twice)
before = len(df)
df = df.drop_duplicates(subset="order_id", keep="first").copy()
log.append(("Duplicate rows removed", before - len(df)))

# 2. Dates: four formats, each identifiable by its separator (no guessing day vs month)
def parse_date(s):
    s = s.strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%m/%d/%Y", "%d %b %Y"):
        try:
            return pd.to_datetime(s, format=fmt)
        except ValueError:
            continue
    return pd.NaT

df["order_date"] = df["order_date"].map(parse_date)
log.append(("Unparseable dates", int(df["order_date"].isna().sum())))

# 3. Product names: trim, collapse spaces, fix case, fuzzy-match typos to the real menu
def canon_product(s):
    key = re.sub(r"\s+", " ", s.strip()).title()
    if key in CANON:
        return key
    m = difflib.get_close_matches(key, CANON, n=1, cutoff=0.75)
    return m[0] if m else "UNMATCHED"

raw_products = df["product"].copy()
df["product"] = raw_products.map(canon_product)
log.append(("Product names corrected", int((raw_products != df["product"]).sum())))
log.append(("Products that could not be matched", int((df["product"] == "UNMATCHED").sum())))

# 4. Prices: strip euro sign / 'EUR', convert decimal comma to point
def parse_price(s):
    s = s.replace("€", "").replace("EUR", "").strip().replace(",", ".")
    return float(s)

df["unit_price"] = df["unit_price"].map(parse_price)

# 5. Quantity: blanks cannot be guessed -> excluded from revenue and logged
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
missing_qty = int(df["quantity"].isna().sum())
log.append(("Rows with missing quantity (excluded from revenue)", missing_qty))
df = df.dropna(subset=["quantity"]).copy()
df["quantity"] = df["quantity"].astype(int)

# 6. Channel: standardise case, fill blanks
chan_raw = df["channel"].copy()
df["channel"] = chan_raw.str.strip().str.title().replace("", "Unknown")
log.append(("Channel values standardised or filled", int((chan_raw != df["channel"]).sum())))

# 7. Revenue + refund flag (negative quantity = refund)
df["revenue_eur"] = (df["quantity"] * df["unit_price"]).round(2)
df["is_refund"] = df["quantity"] < 0
log.append(("Refund rows (negative quantity, kept)", int(df["is_refund"].sum())))

df = df.sort_values("order_date").reset_index(drop=True)
df["month"] = df["order_date"].dt.strftime("%Y-%m")
log.append(("Rows in clean file", len(df)))

# ---------- summaries ----------
gross = df[~df.is_refund].revenue_eur.sum()
refunds = df[df.is_refund].revenue_eur.sum()
net = df.revenue_eur.sum()

monthly = df.groupby("month").agg(net_revenue=("revenue_eur", "sum"),
                                  orders=("order_id", "count")).round(2).reset_index()
product = (df[~df.is_refund].groupby("product")
           .agg(units=("quantity", "sum"), revenue=("revenue_eur", "sum"))
           .round(2).sort_values("revenue", ascending=False).reset_index())
channel = (df.groupby("channel").agg(net_revenue=("revenue_eur", "sum"),
                                     orders=("order_id", "count"))
           .round(2).sort_values("net_revenue", ascending=False).reset_index())
weekday = df.assign(wd=df.order_date.dt.day_name()).groupby("wd").revenue_eur.sum().round(2)
weekday = weekday.reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                           "Saturday", "Sunday"]).reset_index()
weekday.columns = ["weekday", "net_revenue"]

kpi = {
    "net_revenue": round(float(net), 2),
    "gross_sales": round(float(gross), 2),
    "refunds": round(float(refunds), 2),
    "orders": int(len(df)),
    "avg_order_value": round(float(df[~df.is_refund].revenue_eur.mean()), 2),
    "top_product": product.iloc[0]["product"],
}

# ---------- outputs ----------
out = df[["order_id", "order_date", "product", "quantity", "unit_price", "revenue_eur",
          "channel", "is_refund"]]
out.to_csv("clean_sales.csv", index=False)

with pd.ExcelWriter("cafe_sales_clean_report.xlsx", engine="openpyxl") as xw:
    out.to_excel(xw, "Clean_Data", index=False)
    monthly.to_excel(xw, "Monthly", index=False)
    product.to_excel(xw, "Products", index=False)
    channel.to_excel(xw, "Channels", index=False)
    weekday.to_excel(xw, "Weekdays", index=False)
    pd.DataFrame(log, columns=["Cleaning step", "Count"]).to_excel(xw, "Cleaning_Log", index=False)
    for ws in xw.book.worksheets:
        for col in ws.columns:
            width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(width + 2, 12), 55)
        ws.freeze_panes = "A2"
    xw.book["Clean_Data"].column_dimensions["B"].width = 14
    for row in xw.book["Clean_Data"].iter_rows(min_row=2, min_col=2, max_col=2):
        for c in row:
            c.number_format = "yyyy-mm-dd"

data = {
    "kpi": kpi, "log": [{"step": a, "count": b} for a, b in log],
    "monthly": monthly.to_dict("records"), "product": product.to_dict("records"),
    "channel": channel.to_dict("records"), "weekday": weekday.to_dict("records"),
}
with open("dashboard_data.json", "w") as f:
    json.dump(data, f)

for a, b in log:
    print(f"{a}: {b}")
print(kpi)
