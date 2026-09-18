"""w38-2 Lab — callbacks that scale.

The LAYOUT is given complete (controls, KPI row, two charts, a dcc.Store) — that's
w38-1's material, not today's. Today is entirely about the CALLBACK, escalated:

    1. multi-INPUT  : `filter_data` below takes TWO Inputs (regions, products) and
                       writes the result to dcc.Store — read it, it's given.
    2. multi-OUTPUT : `render_kpis` (TODO 1) must produce THREE Outputs from TWO
                       Inputs (the store + the metric radio).
    3. dcc.Store    : `render_line` (given) and `render_bar` (TODO 2) both READ the
                       same store — that's how state is shared without globals.

Run it (then open http://127.0.0.1:8050, Ctrl-C to stop):

    uv run --project ../../project python lab.py

Fill in every # TODO. With debug=True the browser hot-reloads as you save.
When it works — including with regions/products cleared to nothing — `git commit`.
"""
import io

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dcc, html

# --- data + helpers (done for you) -----------------------------------------
sales = pd.read_csv("data/sales.csv", parse_dates=["date"])
regions = sorted(sales["region"].unique())
products = sorted(sales["product"].unique())
METRICS = {"revenue_kdkk": "Revenue (kDKK)", "units": "Units"}


def df_to_store(df):
    """DataFrame -> JSON string for dcc.Store."""
    return df.to_json(orient="split", date_format="iso")


def df_from_store(data):
    """What dcc.Store gives back -> DataFrame (with date re-parsed)."""
    df = pd.read_json(io.StringIO(data), orient="split")
    df["date"] = pd.to_datetime(df["date"])
    return df


# --- app + layout (done for you) --------------------------------------------
app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])


def kpi_card(title, value_id):
    return dbc.Card(dbc.CardBody([html.Div(title, className="text-muted"),
                                  html.H3(id=value_id, className="mb-0")]))


controls = dbc.Card(dbc.CardBody([
    html.Label("Regions"),
    dcc.Dropdown(id="region-dd", options=[{"label": r, "value": r} for r in regions],
                 value=regions, multi=True),
    html.Label("Products", className="mt-3"),
    dcc.Checklist(id="product-check",
                  options=[{"label": " " + p, "value": p} for p in products],
                  value=products),
    html.Label("Metric", className="mt-3"),
    dcc.RadioItems(id="metric-radio",
                   options=[{"label": " " + lbl, "value": col} for col, lbl in METRICS.items()],
                   value="revenue_kdkk"),
]))

app.layout = dbc.Container([
    html.H2("Sales Explorer", className="my-3"),
    dcc.Store(id="filtered"),                      # <- shared state lives here (Part 3)
    dbc.Row([
        dbc.Col(controls, md=3),
        dbc.Col([
            dbc.Row([
                dbc.Col(kpi_card("Total", "kpi-total"), md=4),
                dbc.Col(kpi_card("Avg / day", "kpi-avg"), md=4),
                dbc.Col(kpi_card("Top region", "kpi-top"), md=4),
            ], className="mb-3 g-3"),
            dcc.Graph(id="line-graph"),
            dcc.Graph(id="bar-graph"),
        ], md=9),
    ], className="g-3"),
], fluid=True)


# ============================================================================
# GIVEN — WORKED EXAMPLE #1: a multi-INPUT callback that WRITES the store.
# Two Inputs -> two arguments, in order. Study the empty-selection guard: an
# empty multi-select gives `.isin([])`, which matches zero rows — handle it
# explicitly rather than letting it ripple into every panel.
# ============================================================================
@callback(
    Output("filtered", "data"),
    Input("region-dd", "value"),
    Input("product-check", "value"),
)
def filter_data(sel_regions, sel_products):
    sel_regions = sel_regions or []
    sel_products = sel_products or []
    d = sales.loc[sales["region"].isin(sel_regions) & sales["product"].isin(sel_products)]
    return df_to_store(d)


# ============================================================================
# TODO 1 — a multi-OUTPUT callback that READS the store (+ the metric radio)
# and fills the three KPI cards. This is also your second multi-Input: the
# store's data AND the metric are two independent Inputs.
# ============================================================================
# @callback(
#     Output("kpi-total", "children"),
#     Output("kpi-avg", "children"),
#     Output("kpi-top", "children"),
#     Input("filtered", "data"),        # <- the SHARED store, written by filter_data
#     Input("metric-radio", "value"),   # <- a second, independent Input
# )
# def render_kpis(data, metric):
#     d = df_from_store(data)
#     if d.empty:
#         return "–", "–", "–"          # guard: nothing selected, don't crash
#     unit  = "kDKK" if metric == "revenue_kdkk" else "units"
#     total = d[metric].sum()
#     avg   = d.groupby("date")[metric].sum().mean()
#     top   = d.groupby("region")[metric].sum().idxmax()
#     return f"{total:,.0f} {unit}", f"{avg:,.0f} {unit}", top


# ============================================================================
# GIVEN — WORKED EXAMPLE #2: another callback reading the SAME store. Notice
# it never touches `filter_data` — any number of callbacks may read a store
# that one callback writes.
# ============================================================================
@callback(
    Output("line-graph", "figure"),
    Input("filtered", "data"),
    Input("metric-radio", "value"),
)
def render_line(data, metric):
    d = df_from_store(data)
    label = METRICS[metric]
    if d.empty:
        return px.line(title="No data for this selection")
    daily = d.groupby(["date", "region"], as_index=False)[metric].sum()
    return px.line(daily, x="date", y=metric, color="region", title=f"{label} over time")


# ============================================================================
# TODO 2 — extend the given pattern yourself: a bar chart of the metric by
# region, reading the same store + metric. Mirror render_line above.
# ============================================================================
# @callback(
#     Output("bar-graph", "figure"),
#     Input("filtered", "data"),
#     Input("metric-radio", "value"),
# )
# def render_bar(data, metric):
#     d = df_from_store(data)
#     label = METRICS[metric]
#     if d.empty:
#         return px.bar(title="No data for this selection")
#     by_region = d.groupby("region", as_index=False)[metric].sum()
#     return px.bar(by_region.sort_values(metric), x=metric, y="region", orientation="h",
#                   title=f"{label} by region")


if __name__ == "__main__":
    app.run(debug=True)

# --- when it works ----------------------------------------------------------
# uv run --project ../../project python lab.py   # runs cleanly, clears don't crash
# git add -A
# git commit -m "Complete w38-2 lab: multi-input -> multi-output -> dcc.Store"
