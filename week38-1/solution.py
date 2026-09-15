"""w38-1 Lab — WORKED SOLUTION (instructor).

The completed first Dash app: layout with html + dcc + dash-bootstrap-components
(a static KPI stat row plus the region control), and one @callback wiring the
dropdown (Input) to the graph (Output).

Run it:
    uv run --project ../../project python solution.py
then open http://127.0.0.1:8050 (Ctrl-C to stop).

Keep this out of the student handout.
"""
from pathlib import Path

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dcc, html

# --- data -----------------------------------------------------------------
DATA = Path(__file__).parent / "data" / "sales.csv"
sales = pd.read_csv(DATA, parse_dates=["date"])
regions = sorted(sales["region"].unique())

# --- app ------------------------------------------------------------------
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])


def kpi_card(title, value):
    """A reusable KPI card: a label + a big number."""
    return dbc.Card(
        dbc.CardBody(
            [
                html.Div(title, className="text-muted"),
                html.H3(value, className="mb-0"),
            ]
        )
    )


# --- headline KPIs, computed ONCE at startup ------------------------------
_total_rev = sales["revenue_kdkk"].sum()
_total_units = int(sales["units"].sum())
_avg_daily = sales.groupby("date")["revenue_kdkk"].sum().mean()

# --- layout ---------------------------------------------------------------
app.layout = dbc.Container(
    [
        html.H2("Regional Sales Explorer", className="my-3"),
        # TODO 1 solved: KPI stat row
        dbc.Row(
            [
                dbc.Col(kpi_card("Total revenue", f"{_total_rev:,.0f} kDKK"), md=4),
                dbc.Col(kpi_card("Total units", f"{_total_units:,}"), md=4),
                dbc.Col(kpi_card("Avg revenue / day", f"{_avg_daily:,.0f} kDKK"), md=4),
            ],
            className="mb-3 g-3",
        ),
        dbc.Row(
            [
                dbc.Col(
                    dbc.Card(
                        dbc.CardBody(
                            [
                                html.Label("Region"),
                                # TODO 2 solved:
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
                # TODO 3 solved:
                dbc.Col(dcc.Graph(id="revenue-graph"), width=9),
            ]
        ),
    ],
    fluid=True,
)


# --- callback -------------------------------------------------------------
# TODO 4 solved: one Input (dropdown value) -> one Output (graph figure).
@callback(
    Output("revenue-graph", "figure"),
    Input("region-dd", "value"),
)
def update_graph(region):
    """Return a daily-revenue line chart for the chosen region."""
    d = sales.loc[sales["region"] == region]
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
