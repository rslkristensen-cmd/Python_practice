"""Mock exam — BUILD STEP 4/10: + Section 1's static card, no callback yet.

Section 1's card (ridership dropdown + a placeholder graph + a placeholder caption)
is added to the layout — but nothing feeds it yet. Run it and the card appears with
an empty chart; the controls don't do anything to it until the next step.

    uv run 04_section1_layout.py

then open http://127.0.0.1:8050 (Ctrl-C to stop).

Diff against the previous step:  diff -u 03_filter_store.py 04_section1_layout.py
"""

import io
import dash_bootstrap_components as dbc
import pandas as pd
from dash import Dash, Input, Output, callback, dcc, html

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


# the app instance — every layout element and callback below attaches to this
app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])


def kpi_card(title, value_id):
    return dbc.Card(dbc.CardBody([html.Div(title),
                                  html.H5(id=value_id)]))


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

# ---------------------------- NEW IN THIS STEP ----------------------------
# Section 1: ridership over time, split by zone
section1 = dbc.Card(dbc.CardBody([
    dbc.Row([
        dbc.Col(html.Strong("Ridership"), md=7),
        dbc.Col(dcc.Dropdown(id="s1-plot-dd",
                             options=[{"label": "Rides", "value": "rides"},
                                      {"label": "Revenue", "value": "revenue_dkk"}],
                             value="rides", clearable=False), md=5),
    ]),
    dcc.Graph(id="s1-graph", figure={}, config={"displayModeBar": False}),
    html.P(id="s1-caption"),
]))
# ----------------------------------------------------------------------------

# Sections sit side by side (md=4 each), not stacked full-width — that's what keeps
# the whole dashboard inside one screen.
app.layout = dbc.Container([
    html.H4("CityCykel Aarhus — Fleet Monitor"),
    dcc.Store(id="filtered"),   # holds the shared-controls' filtered rows, read by every section
    shared_controls,
    html.Hr(),
    kpi_row,
    html.Div(),
    dbc.Row([
        dbc.Col(section1, md=4),
    ]),
], fluid=True)


# --- filter callback: multi-input -> dcc.Store ------------------------------
# reads the shared controls, filters rides_df once, and stores the result
@callback(
    Output("filtered", "data"),
    Input("zone-check", "value"),
    Input("window-dd", "value"),
)
def filter_data(sel_zones, window):
    sel_zones = sel_zones or []
    d = rides_df.loc[rides_df["zone"].isin(sel_zones)]
    days = WINDOWS[window]
    if days is not None:
        cutoff = MAX_DATE - pd.Timedelta(days=days)
        d = d.loc[d["date"] > cutoff]
    return df_to_store(d)


# --- KPI row -------------------------------------------------------------
# fills the KPI cards — depends only on the shared filtered store
@callback(
    Output("kpi-total-rides", "children"),
    Output("kpi-total-revenue", "children"),
    Output("kpi-top-zone", "children"),
    Input("filtered", "data"),
)
def render_kpis(data):
    d = df_from_store(data)
    if d.empty:
        return "–", "–", "–"

    total_rides = d["rides"].sum()
    total_revenue = d["revenue_dkk"].sum()
    top_zone = d.groupby("zone")["rides"].sum().idxmax()
    return f"{total_rides:,.0f}", f"{total_revenue:,.0f} DKK", top_zone


if __name__ == "__main__":
    app.run(debug=True)
