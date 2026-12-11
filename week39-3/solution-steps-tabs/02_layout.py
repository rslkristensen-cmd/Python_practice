"""Mock exam — BUILD STEP 2/10, TABS LAYOUT (Option B): general layout only.

Identical to `../solution-steps/02_layout.py` — there are no section cards yet, so
grid vs. tabs hasn't come up. The `Dash` app, the shared controls, and the KPI row.

    uv run 02_layout.py

then open http://127.0.0.1:8050 (Ctrl-C to stop).

Diff against the previous step:  diff -u 01_data_and_helpers.py 02_layout.py
Diff against the grid version of this step:  diff -u ../solution-steps/02_layout.py 02_layout.py
"""

import io
import dash_bootstrap_components as dbc
import pandas as pd
from dash import Dash, dcc, html

rides_df = pd.read_csv("data/citybike.csv", parse_dates=["date"])
ZONES = sorted(rides_df["zone"].unique())
MAX_DATE = rides_df["date"].max()
WINDOWS = {"30d": 30, "90d": 90, "full": None}
CHART_HEIGHT = 300     # fixed height so 3 side-by-side charts fit one screen, no scrolling
GREY = "#c8c8c8"       # non-highlighted series — "grey is restraint," not boring
HIGHLIGHT = "#1f77b4"
STATUS_COLORS = {"Normal": "#2ca02c", "Warning": "#ff7f0e", "Critical": "#d62728"}


# dcc.Store only holds strings/JSON, not a DataFrame directly — round-trip through JSON.
def df_to_store(df: pd.DataFrame) -> str:
    return df.to_json(orient="split", date_format="iso")


def df_from_store(data: str) -> pd.DataFrame:
    df = pd.read_json(io.StringIO(data), orient="split")
    df["date"] = pd.to_datetime(df["date"])   # dates round-trip as strings; parse back
    return df


# Shared declutter pass for every chart: no vertical gridlines, faint horizontal ones,
# legend moved below (out of the plot area), zero-baseline only where length = magnitude.
def style_chart(fig, zero_baseline=False):
    fig.update_layout(
        height=CHART_HEIGHT,
        margin={"l": 40, "r": 10, "t": 40, "b": 30},
        plot_bgcolor="white",
        paper_bgcolor="white",
        legend={"orientation": "h", "y": -0.25, "title": None},
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#eee", zeroline=False, rangemode="tozero" if zero_baseline else "normal")
    return fig


# ---------------------------- NEW IN THIS STEP ----------------------------
# the app instance — every layout element and callback below attaches to this
app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
# ----------------------------------------------------------------------------


def kpi_card(title, value_id):
    return dbc.Card(dbc.CardBody([html.Div(title),
                                  html.H5(id=value_id)]))


# ---------------------------- NEW IN THIS STEP ----------------------------
# filters every section reads from: which zones, how far back
shared_controls = dbc.Row([
    dbc.Col([
        html.Label("Zones"),
        dcc.Checklist(id="zone-check",
                      options=[{"label": " " + z, "value": z} for z in ZONES],
                      value=ZONES, inline=True),
    ], md=8),
    dbc.Col([
        html.Label("Time window"),
        dcc.Dropdown(id="window-dd",
                     options=[{"label": "Last 30 days", "value": "30d"},
                              {"label": "Last 90 days", "value": "90d"},
                              {"label": "Full year", "value": "full"}],
                     value="90d", clearable=False),
    ], md=4),
])

# KPI cards — blank until the filter callback (next step) fills them in
kpi_row = dbc.Row([
    dbc.Col(kpi_card("Total rides", "kpi-total-rides"), md=4),
    dbc.Col(kpi_card("Total revenue (DKK)", "kpi-total-revenue"), md=4),
    dbc.Col(kpi_card("Top zone", "kpi-top-zone"), md=4),
])
# ----------------------------------------------------------------------------

app.layout = dbc.Container([
    html.H4("CityCykel Aarhus — Fleet Monitor"),
    shared_controls,
    html.Hr(),
    kpi_row,
    html.Div(),
], fluid=True)


if __name__ == "__main__":
    app.run(debug=True)
