"""w38-1 Lab — build your first Dash app.

Unlike earlier labs, a Dash app is NOT run cell-by-cell — it's a script you run,
then view in the browser:

    uv run --project ../../project python lab.py

...then open http://127.0.0.1:8050 and stop with Ctrl-C.

Fill in every # TODO, save, and the app hot-reloads in the browser (debug=True).
Goal: a dropdown that redraws a revenue chart — one Input, one Output — plus a
static KPI stat row built with the dbc.Card helper-function pattern.
When it works, `git commit`.
"""
from pathlib import Path

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dcc, html

# --- data (done for you) --------------------------------------------------
DATA = Path(__file__).parent / "data" / "sales.csv"
sales = pd.read_csv(DATA, parse_dates=["date"])
regions = sorted(sales["region"].unique())

# --- app (done for you) ---------------------------------------------------
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])


def kpi_card(title, value):
    """A reusable KPI card: a label + a big number (done for you)."""
    return dbc.Card(
        dbc.CardBody(
            [
                html.Div(title, className="text-muted"),
                html.H3(value, className="mb-0"),
            ]
        )
    )


# --- headline KPIs, computed ONCE at startup (done for you) ----------------
_total_rev = sales["revenue_kdkk"].sum()
_total_units = int(sales["units"].sum())
_avg_daily = sales.groupby("date")["revenue_kdkk"].sum().mean()

# --- layout ---------------------------------------------------------------
# The layout is a tree of components. Fill in the two interactive pieces.
app.layout = dbc.Container(
    [
        html.H2("Regional Sales Explorer", className="my-3"),
        # TODO 1: a KPI stat row — a dbc.Row of THREE dbc.Col(md=4), each
        #   holding a kpi_card(...). Use these (title, value) pairs:
        #     ("Total revenue",     f"{_total_rev:,.0f} kDKK")
        #     ("Total units",       f"{_total_units:,}")
        #     ("Avg revenue / day", f"{_avg_daily:,.0f} kDKK")
        # dbc.Row([dbc.Col(kpi_card(...), md=4), ...], className="mb-3 g-3"),
        dbc.Row(
            [
                dbc.Col(kpi_card("Total revenue", f"{_total_rev:,.0f} kDKK"), md=4),
                dbc.Col(kpi_card("Total units", f"{_total_units:,}"), md=4),
                dbc.Col(kpi_card("Avg revenue / day", f"{_avg_daily:,.0f} kDKK"), md=4),
            ],
            className="mb-3 g-3"),
        dbc.Row(
            [
                dbc.Col(
                    dbc.Card(
                        dbc.CardBody(
                            [
                                html.Label("Region"),
                                # TODO 2: a dcc.Dropdown with:
                                #   id="region-dd"
                                #   options=[{"label": r, "value": r} for r in regions]
                                #   value=regions[0]
                                #   clearable=False
                                # dcc.Dropdown(...)
                                dcc.Dropdown(
                                    id="region-dd",
                                    options=[{"label": r, "value": r} for r in regions],
                                    value=regions[0],
                                    clearable=False,
                                ),
                            ]
                        )
                    ),
                    width=3,
                ),
                # TODO 3: a dbc.Col (width=9) containing a dcc.Graph with
                #   id="revenue-graph"
                # dbc.Col(dcc.Graph(id=...), width=9),
                dbc.Col(dcc.Graph(id="revenue-graph"), width=9),
            ]
        ),
    ],
    fluid=True,
)


# --- callback -------------------------------------------------------------
# TODO 4: wire the dropdown to the graph.
#   - Decorate the function with @callback(
#         Output("revenue-graph", "figure"),
#         Input("region-dd", "value"),
#     )
#   - The function takes `region`, filters `sales` to that region, builds a
#     daily-revenue line with plotly express, and RETURNS the figure.
#     (Dash calls it for you whenever the dropdown changes — you never call it.)

# def update_graph(region):
#     d = sales.loc[sales["region"] == region]
#     daily = d.groupby("date", as_index=False)["revenue_kdkk"].sum()
#     fig = px.line(daily, x="date", y="revenue_kdkk",
#                   title=f"Daily revenue — {region}")
#     return fig

@callback(
    Output("revenue-graph", "figure"),
    Input("region-dd", "value"),
)

def update_graph(region):
    d=sales.loc[sales["region"] == region]
    daily = d.groupby("date", as_index=False)["revenue_kdkk"].sum()
    fig = px.line(
        daily,
        x="date", y="revenue_kdkk",
        title=f"Daily revenue — {region}",
        labels={"revenue_kdkk": "Revenue (kDKK)", "date": ""},
    )
    return fig

if __name__ == "__main__":
    app.run(debug=True)

# --- when it works ---------------------------------------------------------
# git add -A
# git commit -m "Complete w38-1 lab: first Dash app with a KPI row and one callback"
