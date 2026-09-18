"""w38-2 Lab — worked solution.

The completed Sales Explorer: a multi-input filter callback writes a dcc.Store;
a multi-output KPI callback and two chart callbacks each read it.

Run it:
    uv run --project ../../project python solution.py
then open http://127.0.0.1:8050 (Ctrl-C to stop).
"""
import io

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dcc, html

# --- data + helpers ---------------------------------------------------------
sales = pd.read_csv("data/sales.csv", parse_dates=["date"])
regions = sorted(sales["region"].unique())
products = sorted(sales["product"].unique())
METRICS = {"revenue_kdkk": "Revenue (kDKK)", "units": "Units"}


def df_to_store(df):
    return df.to_json(orient="split", date_format="iso")


def df_from_store(data):
    df = pd.read_json(io.StringIO(data), orient="split")
    df["date"] = pd.to_datetime(df["date"])
    return df


# --- app + layout (given) ---------------------------------------------------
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
    dcc.Store(id="filtered"),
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


# --- callback 1: multi-INPUT filter -> dcc.Store ---------------------------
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


# --- TODO 1 solved: multi-OUTPUT KPI callback, reading the store -----------
@callback(
    Output("kpi-total", "children"),
    Output("kpi-avg", "children"),
    Output("kpi-top", "children"),
    Input("filtered", "data"),
    Input("metric-radio", "value"),
)
def render_kpis(data, metric):
    d = df_from_store(data)
    if d.empty:
        return "–", "–", "–"
    unit = "kDKK" if metric == "revenue_kdkk" else "units"
    total = d[metric].sum()
    avg = d.groupby("date")[metric].sum().mean()
    top = d.groupby("region")[metric].sum().idxmax()
    return f"{total:,.0f} {unit}", f"{avg:,.0f} {unit}", top


# --- callback: line chart, reading the store -------------------------------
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


# --- TODO 2 solved: bar chart, reading the store ---------------------------
@callback(
    Output("bar-graph", "figure"),
    Input("filtered", "data"),
    Input("metric-radio", "value"),
)
def render_bar(data, metric):
    d = df_from_store(data)
    label = METRICS[metric]
    if d.empty:
        return px.bar(title="No data for this selection")
    by_region = d.groupby("region", as_index=False)[metric].sum()
    return px.bar(by_region.sort_values(metric), x=metric, y="region", orientation="h",
                  title=f"{label} by region")


if __name__ == "__main__":
    app.run(debug=True)
