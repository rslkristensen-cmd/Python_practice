"""Mock exam — BONUS STEP 11/11, TABS LAYOUT (Option B): captions behind a hover tooltip.

Not part of the required build — `10_final_polish.py` is already a complete, correct
answer to the brief. This step swaps each section's static caption `html.P` for a
small ℹ️ icon (`info_icon`) plus a `dbc.Tooltip` that shows the same text on hover —
`dbc` handles the show/hide itself, no extra callback wiring needed. Section 1's
caption is dynamic (built inside its render callback, since it depends on the chosen
metric), so its `Output` targets the Tooltip's `children` directly instead of an
`html.P`'s; Sections 2 and 3's captions are static text, so they move straight into
their `dbc.Tooltip`'s children with no callback involved at all.

    uv run 11_bonus_caption_tooltip.py

then open http://127.0.0.1:8050 (Ctrl-C to stop) — hover the ℹ️ next to each section
title to see its caption.

Diff against the previous step (the whole bonus, isolated):
    diff -u 10_final_polish.py 11_bonus_caption_tooltip.py
Diff against the reference solution (docstring + walkthrough comments only):
    diff -u 11_bonus_caption_tooltip.py ../solution-tabs-caption-hover/app.py
Diff against the grid version's bonus step:
    diff -u ../solution-steps/11_bonus_caption_tooltip.py 11_bonus_caption_tooltip.py
"""
import io
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dash_table, dcc, html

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
def info_icon(icon_id):
    """A small 'hover me' affordance next to a section title."""
    return html.Span(" ℹ️", id=icon_id, className="ms-1",
                      style={"cursor": "help"})
# ----------------------------------------------------------------------------


# the app instance — every layout element and callback below attaches to this
app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])


def kpi_card(title, value_id):
    return dbc.Card(dbc.CardBody([html.Div(title, className="text-muted small"),
                                  html.H5(id=value_id, className="mb-0")]))


# filters every section reads from: which zones, how far back
shared_controls = dbc.Row([
    dbc.Col([
        html.Label("Zones", className="small text-muted mb-0"),
        dcc.Checklist(id="zone-check",
                      options=[{"label": " " + z, "value": z} for z in ZONES],
                      value=ZONES, inline=True),
    ], md=8),
    dbc.Col([
        html.Label("Time window", className="small text-muted mb-0"),
        dcc.Dropdown(id="window-dd",
                     options=[{"label": "Last 30 days", "value": "30d"},
                              {"label": "Last 90 days", "value": "90d"},
                              {"label": "Full year", "value": "full"}],
                     value="90d", clearable=False),
    ], md=4),
], className="align-items-end g-3")

# KPI cards — blank until the filter callback fills them in
kpi_row = dbc.Row([
    dbc.Col(kpi_card("Total rides", "kpi-total-rides"), md=4),
    dbc.Col(kpi_card("Total revenue (DKK)", "kpi-total-revenue"), md=4),
    dbc.Col(kpi_card("Top zone", "kpi-top-zone"), md=4),
], className="g-3")

# Section 1: ridership over time, split by zone
section1 = dbc.Card(dbc.CardBody([
    dbc.Row([
        dbc.Col([html.Strong("Ridership"), info_icon("s1-info")], md=7),
        dbc.Col(dcc.Dropdown(id="s1-plot-dd",
                             options=[{"label": "Rides", "value": "rides"},
                                      {"label": "Revenue", "value": "revenue_dkk"}],
                             value="rides", clearable=False), md=5),
    ], className="mb-2 align-items-center"),
    dcc.Graph(id="s1-graph", config={"displayModeBar": False}),
    dbc.Tooltip(id="s1-tooltip", target="s1-info", placement="right"),
]))

# Section 2: per-zone maintenance/battery distribution
section2 = dbc.Card(dbc.CardBody([
    dbc.Row([
        dbc.Col([html.Strong("Fleet Health"), info_icon("s2-info")], md=12),
    ], className="mb-2"),
    dbc.Tooltip("Histogram of daily values for the selected zone/metric — bar height "
                "is how many days fell in that range, so a tall bar means that value "
                "was typical, not rare.", target="s2-info", placement="right"),
    dbc.Row([
        dbc.Col(dcc.Dropdown(id="s2-zone-dd", clearable=False), md=6),
        dbc.Col(dcc.RadioItems(id="s2-metric-radio",
                               options=[{"label": " Maintenance", "value": "maintenance_hours"},
                                        {"label": " Battery %", "value": "avg_battery_pct"}],
                               value="maintenance_hours", inline=True,
                               className="small"), md=6),
    ], className="mb-2"),
    dcc.Graph(id="s2-hist", config={"displayModeBar": False}),
    dash_table.DataTable(id="s2-summary", style_cell={"textAlign": "left", "fontSize": 13},
                         style_as_list_view=True),
]))

# Section 3: temperature/rides/revenue/maintenance correlations
section3 = dbc.Card(dbc.CardBody([
    dbc.Row([
        dbc.Col([html.Strong("Weather & Demand"), info_icon("s3-info")], md=12),
    ], className="mb-2"),
    dbc.Tooltip("Each point is one day. Colour shows that day's status (green = "
                "Normal, orange = Warning, red = Critical); tick the trend box to see "
                "the overall line direction between the two chosen variables.",
                target="s3-info", placement="right"),
    dbc.Row([
        dbc.Col(dcc.Dropdown(id="s3-x-dd",
                             options=[{"label": "Temperature", "value": "temp_c"},
                                      {"label": "Rides", "value": "rides"}],
                             value="temp_c", clearable=False), md=5),
        dbc.Col(dcc.Dropdown(id="s3-y-dd",
                             options=[{"label": "Revenue", "value": "revenue_dkk"},
                                      {"label": "Maintenance", "value": "maintenance_hours"}],
                             value="revenue_dkk", clearable=False), md=5),
        dbc.Col(dcc.Checklist(id="s3-trend-check",
                              options=[{"label": " Trend", "value": "trend"}],
                              value=[], className="small mt-2"), md=2),
    ], className="mb-2"),
    dcc.Graph(id="s3-scatter", config={"displayModeBar": False}),
]))

# THE ONE STRUCTURAL DIFFERENCE from the plain grid version: dbc.Tabs (one tab per
# section) instead of a dbc.Row of three side-by-side dbc.Cols. Bootstrap only shows
# the active tab's pane (the others stay in the DOM, hidden via CSS), so all three
# render callbacks below still fire normally — they just aren't all visible at once.
section_tabs = dbc.Tabs([
    dbc.Tab(section1, label="Ridership Overview", tab_id="tab-1"),
    dbc.Tab(section2, label="Fleet Health", tab_id="tab-2"),
    dbc.Tab(section3, label="Weather & Demand", tab_id="tab-3"),
], active_tab="tab-1")

app.layout = dbc.Container([
    html.H4("CityCykel Aarhus — Fleet Monitor", className="my-2"),
    dcc.Store(id="filtered"),   # holds the shared-controls' filtered rows, read by every section
    shared_controls,
    html.Hr(className="my-2"),
    kpi_row,
    html.Div(className="my-2"),
    section_tabs,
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


# --- Section 1 ---------------------------------------------------------------
# draws the ridership line chart; its caption now targets the hover tooltip's children
@callback(
    Output("s1-graph", "figure"),
    Output("s1-tooltip", "children"),
    Input("filtered", "data"),
    Input("s1-plot-dd", "value"),
)
def render_section1(data, metric):
    d = df_from_store(data)
    label = "Rides" if metric == "rides" else "Revenue (DKK)"
    # caption text depends on which metric is plotted, so it's built here rather
    # than hard-coded — the chart itself (a line-per-zone-over-time) doesn't change
    caption = (f"Daily {label.lower()} over time, one line per zone. Colour "
               "highlights the current top zone (in blue) against the rest (grey).")

    if d.empty:
        return style_chart(px.line(title="No data for this selection")), caption

    top_zone = d.groupby("zone")["rides"].sum().idxmax()
    daily = d.groupby(["date", "zone"], as_index=False)[metric].sum()

    # one highlighted color (the top zone), the rest in neutral grey — a
    # pre-attentive highlight instead of a same-weight legend for every zone
    color_map = {z: (HIGHLIGHT if z == top_zone else GREY) for z in ZONES}
    fig = px.line(daily, x="date", y=metric, color="zone",
                  color_discrete_map=color_map,
                  title=f"{top_zone} leads on {label.lower()}",
                  labels={metric: label, "date": ""})
    style_chart(fig, zero_baseline=True)

    return fig, caption


# --- Section 2 ---------------------------------------------------------------
# keeps the zone dropdown in sync with the shared zone checklist
@callback(
    Output("s2-zone-dd", "options"),
    Output("s2-zone-dd", "value"),
    Input("zone-check", "value"),
)
def update_s2_zone_options(sel_zones):
    sel_zones = sel_zones or []
    options = [{"label": z, "value": z} for z in sel_zones]
    value = sel_zones[0] if sel_zones else None   # None if zone-check is empty — no crash
    return options, value


# draws the histogram + summary table for the selected zone/metric
@callback(
    Output("s2-hist", "figure"),
    Output("s2-summary", "data"),
    Output("s2-summary", "columns"),
    Input("filtered", "data"),
    Input("s2-zone-dd", "value"),
    Input("s2-metric-radio", "value"),
)
def render_section2(data, zone, metric):
    d = df_from_store(data)
    d = d.loc[d["zone"] == zone] if zone else d.iloc[0:0]   # no zone selected -> empty df, not a crash
    label = "Maintenance (hours)" if metric == "maintenance_hours" else "Battery (%)"

    if d.empty:
        return style_chart(px.histogram(title="No data for this selection")), [], []

    mean_val = d[metric].mean()
    fig = px.histogram(d, x=metric, title=f"{zone}: {label} typically near {mean_val:,.1f}",
                       labels={metric: label}, color_discrete_sequence=[HIGHLIGHT])
    style_chart(fig, zero_baseline=True)

    summary = pd.DataFrame({
        "Statistic": ["Mean", "Median", "Std dev"],
        "Value": [mean_val, d[metric].median(), d[metric].std()],
    })
    summary["Value"] = summary["Value"].round(2)
    columns = [{"name": c, "id": c} for c in summary.columns]
    return fig, summary.to_dict("records"), columns


# --- Section 3 ---------------------------------------------------------------
# draws the scatter, with an optional trend line
@callback(
    Output("s3-scatter", "figure"),
    Input("filtered", "data"),
    Input("s3-x-dd", "value"),
    Input("s3-y-dd", "value"),
    Input("s3-trend-check", "value"),
)
def render_section3(data, x, y, trend_selected):
    d = df_from_store(data)
    if d.empty:
        return style_chart(px.scatter(title="No data for this selection"))

    labels = {"temp_c": "Temperature (°C)", "rides": "Rides",
              "revenue_dkk": "Revenue (DKK)", "maintenance_hours": "Maintenance (hours)"}
    # status is a category, not a magnitude — color here separates groups, no
    # single "leading" one to highlight, so all three statuses keep distinct colors
    trendline = "ols" if trend_selected else None
    fig = px.scatter(d, x=x, y=y, color="status",
                     color_discrete_map=STATUS_COLORS, trendline=trendline,
                     title=f"{labels[y]} vs {labels[x]}",
                     labels={x: labels[x], y: labels[y]})
    style_chart(fig)  # not zero-baselined: a correlation plot reads relationship, not magnitude
    return fig


if __name__ == "__main__":
    app.run(debug=True)
