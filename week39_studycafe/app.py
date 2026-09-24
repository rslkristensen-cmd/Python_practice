"""Windfarm Explorer — a Dash demo app.

Section 1 (Production Overview): a farm multi-select + metric dropdown drive
a KPI row and a line chart.
Section 2 (Downtime & Weather): a single-farm dropdown + a metric radio drive
a histogram and a summary table.

Each section follows the multi-INPUT filter callback -> dcc.Store pattern;
one or more callbacks then READ that store.

Run it from this folder:

    uv run python app.py

then open http://127.0.0.1:8050 (Ctrl-C to stop).
"""
import io

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dcc, html

# --- data -------------------------------------------------------------------
windfarm = pd.read_csv("data/windfarm.csv", parse_dates=["date"])
farms = sorted(windfarm["farm"].unique())
METRICS1 = {"power_mwh": "Power Output", "turbines_online": "Turbine Availability"}
METRICS2 = {"downtime_hours": "Downtime Hours", "wind_speed_ms": "Wind Speed (m/s)"}
METRICS3 = {"grid_price_dkk": "Grid Price (DKK)", "downtime_hours": "Downtime Hours"}  # Section 3 Y-axis
METRICS4 = {"wind_speed_ms": "Wind Speed (m/s)", "power_mwh": "Power Output"}  # Section 3 X-axis


def df_to_store(df):
    """DataFrame -> JSON string for dcc.Store."""
    return df.to_json(orient="split", date_format="iso")


def df_from_store(data):
    """What dcc.Store gives back -> DataFrame (with date re-parsed)."""
    df = pd.read_json(io.StringIO(data), orient="split")
    df["date"] = pd.to_datetime(df["date"])
    return df

# the code above can be reused a lot but be aware of the names and that date is what it is called in the data

# --- app ---------------------------------------------------------------------
app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])


def kpi_card(title, value_id):
    """A reusable KPI card."""
    return dbc.Card(
        dbc.CardBody([html.Div(title, className="text-muted"),
                      html.H3(id=value_id, className="mb-0")])
    )


# --- layout --------------------------------------------------------------------
section1 = dbc.Card(dbc.CardBody([
    html.Label("Farms"),
    dcc.Dropdown(id="farm-dd", options=[{"label": f, "value": f} for f in farms],
                 value=farms, multi=True),
    html.Label("Metric", className="mt-3"),
    dcc.Dropdown(id="metric-dd",
                 options=[{"label": lbl, "value": col} for col, lbl in METRICS1.items()],
                 value="power_mwh"),
]))

section2 = dbc.Card(dbc.CardBody([
    html.Label("Farm"),
    dcc.Dropdown(id="farm-single-dd", options=[{"label": f, "value": f} for f in farms],
                 value=farms[0]),
    html.Label("Metric", className="mt-3"),
    dcc.RadioItems(id="metric-radio",
                   options=[{"label": " " + lbl, "value": col} for col, lbl in METRICS2.items()],
                   value="downtime_hours"),
]))

section3 = dbc.Card(dbc.CardBody([
    html.Label("X-axis"),
    dcc.Dropdown(id="metric-x-dd",
                 options=[{"label": lbl, "value": col} for col, lbl in METRICS4.items()],
                 value="wind_speed_ms", clearable=False),
    html.Label("Y-axis", className="mt-3"),
    dcc.Dropdown(id="metric-y-dd",
                 options=[{"label": lbl, "value": col} for col, lbl in METRICS3.items()],
                 value="grid_price_dkk", clearable=False),
]))


app.layout = dbc.Container([
    html.H2("Windfarm Explorer", className="my-3"),
    dcc.Store(id="filtered-prod"),   # Section 1: windfarm rows for the checked farms
    dcc.Store(id="filtered-farm"),   # Section 2: windfarm rows for the one selected farm

    html.H4("Section 1 - Production Overview"),
    dbc.Row([
        dbc.Col(section1, md=3),
        dbc.Col([
            dbc.Row([
                dbc.Col(kpi_card("Total Power (MWh)", "kpi-total"), md=4),
                dbc.Col(kpi_card("Avg turbines online", "kpi-avg"), md=4),
                dbc.Col(kpi_card("Top farm", "kpi-top"), md=4),
            ], className="mb-3 g-3"),
            dcc.Graph(id="line-graph"),
        ], md=9),
    ], className="g-3"),

    html.Hr(),

    html.H4("Section 2 - Downtime & Weather"),
    dbc.Row([
        dbc.Col(section2, md=3),
        dbc.Col([
            dcc.Graph(id="histogram"),
            html.Div(id="summary-table"),
        ], md=9),
    ], className="g-3"),

    html.H4("Section 3 - Price & Performance Correlation"),
    dbc.Row([
        dbc.Col(section3, md=3),
        dbc.Col(dcc.Graph(id="scatterplot"), md=9),
    ], className="g-3"),
], fluid=True)


# =====================  SECTION 1 - Production Overview  ====================

# --- callback 1: multi-INPUT filter -> WRITES the store --------------------
@callback(
    Output("filtered-prod", "data"),
    Input("farm-dd", "value"),
)
def filter_section1(selected_farms):
    # empty-selection guard: an emptied multi-select must not crash downstream
    selected_farms = selected_farms or []
    d = windfarm.loc[windfarm["farm"].isin(selected_farms)]
    return df_to_store(d)


# --- callback 2: multi-OUTPUT KPI row, READS the store ---------------------
# Note: the KPIs are fixed (total power, avg turbines online, top farm) and
# do not depend on metric-dd, so this callback has no Input("metric-dd", ...).
@callback(
    Output("kpi-total", "children"),
    Output("kpi-avg", "children"),
    Output("kpi-top", "children"),
    Input("filtered-prod", "data"),
)
def render_kpis(data):
    d = df_from_store(data)
    if d.empty:
        return "–", "–", "–"
    total = d["power_mwh"].sum()
    avg = d["turbines_online"].mean()
    top = d.groupby("farm")["power_mwh"].sum().idxmax()
    return f"{total:,.0f} MWh", f"{avg:,.1f}", top


# --- callback 3: line chart, READS the store -------------------------------
@callback(
    Output("line-graph", "figure"),
    Input("filtered-prod", "data"),
    Input("metric-dd", "value"),
)
def render_line(data, metric):
    d = df_from_store(data)
    label = METRICS1[metric]
    if d.empty:
        return px.line(title="No data for this selection")
    daily = d.groupby(["date", "farm"], as_index=False)[metric].sum()
    return px.line(daily, x="date", y=metric, color="farm", title=f"{label} over time")


# =====================  SECTION 2 - Downtime & Weather  =====================

# --- callback 4: single-farm filter -> WRITES the store ---------------------
@callback(
    Output("filtered-farm", "data"),
    Input("farm-single-dd", "value"),
)
def filter_section2(selected_farm):
    # empty-selection guard: no farm picked must not crash downstream
    if not selected_farm:
        return df_to_store(windfarm.iloc[0:0])
    d = windfarm.loc[windfarm["farm"] == selected_farm]
    return df_to_store(d)


# --- callback 5: histogram, READS the store ---------------------------------
@callback(
    Output("histogram", "figure"),
    Input("filtered-farm", "data"),
    Input("metric-radio", "value"),
)
def render_histogram(data, metric):
    d = df_from_store(data)
    label = METRICS2[metric]
    if d.empty:
        return px.histogram(title="No data for this selection")
    return px.histogram(d, x=metric, title=f"{label} distribution")


# --- callback 6: summary table, READS the store ------------------------------
@callback(
    Output("summary-table", "children"),
    Input("filtered-farm", "data"),
    Input("metric-radio", "value"),
)
def render_summary(data, metric):
    d = df_from_store(data)
    if d.empty:
        return html.Div("No data for this selection")
    stats = d[metric].agg(["mean", "median", "std"]).round(2)
    table_df = stats.rename("value").reset_index().rename(columns={"index": "stat"})
    return dbc.Table.from_dataframe(table_df, striped=True, bordered=True, hover=True, size="sm")


# =====================  SECTION 3 - Price & Performance Correlation  ========

# --- callback 7: scatter plot (no farm filter here, so no store is needed) ---
@callback(
    Output("scatterplot", "figure"),
    Input("metric-x-dd", "value"),
    Input("metric-y-dd", "value"),
)
def render_scatter(x_col, y_col):
    x_label, y_label = METRICS4[x_col], METRICS3[y_col]
    return px.scatter(windfarm, x=x_col, y=y_col, color="status",
                      labels={x_col: x_label, y_col: y_label},
                      title=f"{y_label} vs {x_label}")


# !!!!! Always remember this has to be debug=True!!!!!!!
if __name__ == "__main__":
    app.run(debug=True)

# git add -A
# git commit -m "Complete w39 study cafe"
