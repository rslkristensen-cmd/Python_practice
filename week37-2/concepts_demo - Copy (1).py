# w37-2 Demo — pandas & plotly Concepts
#
# Instructor/reference demo. Run it top-to-bottom
# (`uv run --project ../../project python concepts_demo.py` from this folder), or
# step through it in the Console section by section.

import pandas as pd
import plotly.express as px

import saleslib

# --- 1. Load & look ----------------------------------------------------------
# Always look at data before touching it. .shape, .head(), .dtypes, .describe()
# are your first four moves on any new DataFrame.
sales = saleslib.load_sales()
regions = saleslib.load_regions()

print(sales.shape)
print(sales.dtypes)          # note: `date` is a real datetime, not text
print(sales.head(3))
print(sales.describe())      # numeric columns only: count/mean/std/min/.../max

# A DataFrame is a table; a single column pulled out is a Series (1-D, still
# has an index). Two ways to pull a column — bracket vs attribute — same object.
print(type(sales))
print(type(sales["region"]))
print(sales["region"] is sales.region)   # True when the name isn't a method/keyword

# --- 2. Selecting & filtering with .loc --------------------------------------
# Select columns — a list of names gives a DataFrame back, not a Series:
print(sales[["region", "revenue_kdkk"]].head(3))

# .loc[rows, cols] — rows on the left, columns on the right. This is the
# workhorse for anything beyond a single whole-column select.
east = sales.loc[sales["region"] == "East", ["date", "product", "revenue_kdkk"]]
print(east.head(3))

# Combine conditions with & / | (never Python's `and`/`or` — those don't
# vectorise over a Series) and wrap each side in parentheses:
big_widget_days = sales.loc[(sales["product"] == "Widgets") & (sales["units"] >= 60)]
print("big widget days:", len(big_widget_days))

# .isin() for "one of several" instead of chaining == with |:
core = sales.loc[sales["region"].isin(["North", "East"])]
print("North/East rows:", len(core))

# ~ negates a boolean mask — "NOT this condition":
not_north = sales.loc[~(sales["region"] == "North")]
print("non-North rows:", len(not_north))

# .query() is a readable alternative to .loc for simple conditions — same result:
same = sales.query("product == 'Widgets' and units >= 60")
print((same.index == big_widget_days.index).all())

# --- 3. groupby / aggregate ---------------------------------------------------
# split-apply-combine: split by a key, apply an aggregation, combine into a table.
by_region = sales.groupby("region")["revenue_kdkk"].sum().sort_values(ascending=False)
print(by_region)

# Several aggregates at once, on several group keys, via .agg() + .reset_index():
summary = (
    sales.groupby(["region", "product"])
    .agg(total_rev=("revenue_kdkk", "sum"), total_units=("units", "sum"), n_days=("units", "count"))
    .reset_index()
)
print(summary.head())

# A derived column from two aggregated columns — average revenue per unit:
summary["rev_per_unit"] = (summary["total_rev"] / summary["total_units"]).round(2)
print(summary.sort_values("rev_per_unit", ascending=False).head())

# groupby + transform broadcasts a group-level stat back onto every row — handy
# for "this row's revenue as a share of its region's total":
sales_share = sales.copy()
sales_share["region_total"] = sales_share.groupby("region")["revenue_kdkk"].transform("sum")
sales_share["pct_of_region"] = (sales_share["revenue_kdkk"] / sales_share["region_total"] * 100).round(2)
print(sales_share.loc[sales_share["region"] == "North", ["date", "revenue_kdkk", "pct_of_region"]].head(3))

# --- 4. merge two tables -------------------------------------------------------
region_rev = sales.groupby("region", as_index=False)["revenue_kdkk"].sum()

# how="left"/"right"/"outer"/"inner" controls which rows survive when keys don't
# fully match on both sides — here they do, so all four give the same result,
# but "left" is worth naming explicitly: "keep every row of the left table".
joined = region_rev.merge(regions, on="region", how="left")
joined["revenue_mdkk"] = saleslib.kdkk_to_mdkk(joined["revenue_kdkk"]).round(2)
joined["pct_of_target"] = (joined["revenue_mdkk"] / joined["q1_target_mdkk"] * 100).round(1)
print(joined[["region", "manager", "revenue_mdkk", "q1_target_mdkk", "pct_of_target"]])

# Which regions are behind target? Filter the joined table, sorted worst-first:
behind = joined.loc[joined["pct_of_target"] < 100].sort_values("pct_of_target")
print(behind[["region", "manager", "pct_of_target"]])

# --- 5. Time series: datetime index, resample, rolling ------------------------
daily = sales.groupby("date")["revenue_kdkk"].sum().sort_index()
print(daily.head())

# resample() re-buckets by calendar frequency — needs a datetime index.
weekly = daily.resample("W").sum()          # week totals
monthly = daily.resample("ME").mean()       # month averages
print("daily points :", len(daily))
print("weekly points:", len(weekly))
print("monthly means:")
print(monthly)

# rolling() slides a fixed-size window along — smooths daily noise into a trend.
daily_smooth = daily.rolling(7).mean()      # 7-day moving average
daily_vol = daily.rolling(7).std()          # 7-day rolling volatility
print(daily_smooth.tail(3))
print(daily_vol.tail(3))

# .diff() and .pct_change() compare each point to the one before it — the
# day-over-day change, useful for "is revenue accelerating or decelerating".
day_over_day = daily.diff()
pct_change = daily.pct_change().round(4)
print(day_over_day.tail(3))
print(pct_change.tail(3))

# --- 6. From perception to code: plotly express --------------------------------
# The marks & channels from w36-1, realised as keyword arguments: x, y (position),
# color (hue), size, symbol, facet_col each map one data column to one channel.

region_daily = sales.groupby(["date", "region"], as_index=False)["revenue_kdkk"].sum()
fig = px.line(
    region_daily,
    x="date", y="revenue_kdkk", color="region",
    title="Daily revenue by region",
    labels={"revenue_kdkk": "Revenue (kDKK)", "date": ""},
)
# fig.show()   # uncomment in Positron to view

# Overlay the smoothed trend for the whole business alongside the raw daily line
# — two traces, one figure, built with plotly.graph_objects for finer control
# than express gives you (the "when express isn't enough" escape hatch).
import plotly.graph_objects as go

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(x=daily.index, y=daily.values, name="daily", mode="lines", opacity=0.4))
fig_trend.add_trace(go.Scatter(x=daily_smooth.index, y=daily_smooth.values, name="7-day avg", mode="lines"))
fig_trend.update_layout(title="Total revenue: daily vs 7-day rolling average")
# fig_trend.show()

# Horizontal bar of region totals, worst-to-target region highlighted via colour
# — a categorical channel doing double duty as an annotation.
totals = joined.copy()
totals["status"] = totals["pct_of_target"].apply(lambda p: "behind target" if p < 100 else "on/above target")
fig_bar = px.bar(
    totals.sort_values("revenue_mdkk"),
    x="revenue_mdkk", y="region", orientation="h",
    color="status",
    title="Total revenue by region, vs Q1 target",
    labels={"revenue_mdkk": "Revenue (mDKK)", "region": ""},
)
# fig_bar.show()

# Four channels at once on a single day's snapshot: x, y (position), color
# (product), size (units) — exactly the marks-and-channels mapping from w36-1.
sample = sales.loc[sales["date"] == "2026-03-02"]
fig_scatter = px.scatter(
    sample,
    x="region", y="revenue_kdkk",
    color="product", size="units",
    title="One day: revenue vs region, coloured by product, sized by units",
)
# fig_scatter.show()

# facet_col: one small-multiple panel per product — comparison without
# overplotting two lines on top of each other.
fig_facet = px.line(
    sales.groupby(["date", "product"], as_index=False)["revenue_kdkk"].sum(),
    x="date", y="revenue_kdkk",
    facet_col="product",
    title="Revenue over time, split by product",
)
# fig_facet.show()

# A fifth channel for good measure — facet_row alongside facet_col makes a grid,
# here splitting by product (columns) and a coarse revenue band (rows):
sales_banded = sales.copy()
sales_banded["revenue_band"] = pd.cut(
    sales_banded["revenue_kdkk"], bins=[0, 40, 70, 200], labels=["low", "mid", "high"]
)
band_daily = (
    sales_banded.groupby(["date", "product", "revenue_band"], as_index=False, observed=True)["units"].sum()
)
fig_grid = px.line(
    band_daily, x="date", y="units",
    facet_col="product", facet_row="revenue_band",
    title="Units sold over time, by product and revenue band",
)
# fig_grid.show()

print("concepts_demo.py ran to the end OK")
