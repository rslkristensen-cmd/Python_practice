# w37-2 Lab — WORKED SOLUTION (instructor)
#
# Fully worked version of `lab.py`. Run it from the SESSION folder in the course
# uv environment:
#
#     uv run python solution.py     (with the project's .venv active)
#
# Charts are created but not shown in a script run — swap `fig` for `fig.show()`
# in Positron to view them. Keep this out of the student handout.

# 1. The uv project & importing your own module  (objective 1)
import pandas as pd
import plotly.express as px

import saleslib

sales = saleslib.load_sales()
print(type(sales))                 # <class 'pandas.DataFrame'>

# 2. Inspect the data  (objective 2)
print(sales.shape)                 # (900, 5) rows, columns
print(sales.columns.tolist())
print(sales.head())
print(sales.dtypes)                # note: `date` is datetime64, not object

# 3. Select & filter with .loc  (objective 2)
print(sales[["region", "revenue_kdkk"]].head())

# Filter rows with a boolean condition, and select columns, using .loc:
east = sales.loc[sales["region"] == "East", ["date", "product", "revenue_kdkk"]]
print(east.head())

# Combine conditions with & (and) / | (or) — each condition in ( ):
big_widget_days = sales.loc[(sales["product"] == "Widgets") & (sales["units"] >= 60)]
print("rows:", len(big_widget_days))

# 4. groupby / aggregate  (objective 2)
by_region = sales.groupby("region")["revenue_kdkk"].sum().sort_values(ascending=False)
print(by_region)

# Multiple aggregations at once, grouping by two keys:
summary = (
    sales.groupby(["region", "product"])
    .agg(total_rev=("revenue_kdkk", "sum"), total_units=("units", "sum"))
    .reset_index()
)
print(summary.head())

# 5. merge two tables  (objective 2)
regions = saleslib.load_regions()
region_rev = sales.groupby("region", as_index=False)["revenue_kdkk"].sum()

joined = region_rev.merge(regions, on="region")
joined["revenue_mdkk"] = saleslib.kdkk_to_mdkk(joined["revenue_kdkk"]).round(2)
joined["pct_of_target"] = (joined["revenue_mdkk"] / joined["q1_target_mdkk"] * 100).round(1)
print(joined[["region", "manager", "revenue_mdkk", "q1_target_mdkk", "pct_of_target"]])

# 6. Time series: datetime index, resample, rolling  (objective 2)
daily = sales.groupby("date")["revenue_kdkk"].sum().sort_index()
print(daily.head())

# Resample to WEEKLY totals (needs a datetime index):
weekly = daily.resample("W").sum()
print("weeks:", len(weekly))

# 7-day rolling average smooths the daily noise:
daily_smooth = daily.rolling(7).mean()
print(daily_smooth.tail(3))

# 7. From perception to code: plotly express  (objective 3)
# The marks & channels from w36-1, expressed as keyword arguments.

# A line chart: x = time (position), y = revenue (position), colour = region (hue).
region_daily = (
    sales.groupby(["date", "region"], as_index=False)["revenue_kdkk"].sum()
)
fig = px.line(
    region_daily,
    x="date", y="revenue_kdkk", color="region",
    title="Daily revenue by region",
    labels={"revenue_kdkk": "Revenue (kDKK)", "date": ""},
)
# fig.show()   # uncomment in Positron to view

# A bar chart of the region totals, with the message region highlighted (w36-1 idea).
totals = sales.groupby("region", as_index=False)["revenue_kdkk"].sum()
fig = px.bar(
    totals.sort_values("revenue_kdkk"),
    x="revenue_kdkk", y="region", orientation="h",
    title="Total revenue by region",
    labels={"revenue_kdkk": "Revenue (kDKK)", "region": ""},
)
# fig.show()

# A scatter mapping FOUR channels at once: x, y (position), colour (product), size (units).
sample = sales.loc[sales["date"] == "2026-03-02"]
fig = px.scatter(
    sample,
    x="region", y="revenue_kdkk",
    color="product",         # hue channel
    size="units",            # size channel
    title="One day: revenue vs region, coloured by product, sized by units",
)
# fig.show()

# Facets: one small-multiple panel per product (the "facet" channel).
fig = px.line(
    sales.groupby(["date", "product"], as_index=False)["revenue_kdkk"].sum(),
    x="date", y="revenue_kdkk",
    facet_col="product",
    title="Revenue over time, split by product",
)
# fig.show()

# 8. Save your work  (objective 4 — the git habit)
# git add -A
# git commit -m "Complete w37-2 lab: pandas wrangling and plotly charts"

print("solution.py ran to the end OK")
