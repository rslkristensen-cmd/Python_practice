"""w39-1 Build Practice — REFERENCE SOLUTION (TA-side, keep out of the handout).

A valid build of `assignment.md`'s "Vindkraft Nord Operations Monitor" — not the only
acceptable one. Run it from inside this folder:

    uv run app.py

then open http://127.0.0.1:8050 (Ctrl-C to stop).
"""
import io
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dash_table, dcc, html

farms_df = pd.read_csv("data/windfarm.csv", parse_dates=["date"])
FARMS = sorted(farms_df["farm"].unique())
MAX_DATE = farms_df["date"].max()
WINDOWS = {"30d": 30, "90d": 90, "full": None}
CHART_HEIGHT = 300     # fixed height so 3 side-by-side charts fit one screen, no scrolling
GREY = "#c8c8c8"       # non-highlighted series — "grey is restraint," not boring
HIGHLIGHT = "#1f77b4"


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


app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])


def kpi_card(title, value_id):
    return dbc.Card(dbc.CardBody([html.Div(title, className="text-muted small"),
                                  html.H5(id=value_id, className="mb-0")]))


shared_controls = dbc.Row([
    dbc.Col([
        html.Label("Farms", className="small text-muted mb-0"),
        dcc.Checklist(id="farm-check",
                      options=[{"label": " " + f, "value": f} for f in FARMS],
                      value=FARMS, inline=True),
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

kpi_row = dbc.Row([
    dbc.Col(kpi_card("Total power (MWh)", "kpi-total-power"), md=4),
    dbc.Col(kpi_card("Avg turbines online", "kpi-avg-turbines"), md=4),
    dbc.Col(kpi_card("Top farm", "kpi-top-farm"), md=4),
], className="g-3")

section1 = dbc.Card(dbc.CardBody([
    dbc.Row([
        dbc.Col(html.Strong("Production"), md=7),
        dbc.Col(dcc.Dropdown(id="s1-plot-dd",
                             options=[{"label": "Power Output", "value": "power_mwh"},
                                      {"label": "Turbine Availability", "value": "turbines_online"}],
                             value="power_mwh", clearable=False), md=5),
    ], className="mb-2 align-items-center"),
    dcc.Graph(id="s1-graph", config={"displayModeBar": False}),
]))

section2 = dbc.Card(dbc.CardBody([
    dbc.Row([
        dbc.Col(dcc.Dropdown(id="s2-farm-dd", clearable=False), md=6),
        dbc.Col(dcc.RadioItems(id="s2-metric-radio",
                               options=[{"label": " Downtime", "value": "downtime_hours"},
                                        {"label": " Wind speed", "value": "wind_speed_ms"}],
                               value="downtime_hours", inline=True,
                               className="small"), md=6),
    ], className="mb-2"),
    dcc.Graph(id="s2-hist", config={"displayModeBar": False}),
    dash_table.DataTable(id="s2-summary", style_cell={"textAlign": "left", "fontSize": 13},
                         style_as_list_view=True),
]))

section3 = dbc.Card(dbc.CardBody([
    dbc.Row([
        dbc.Col(dcc.Dropdown(id="s3-x-dd",
                             options=[{"label": "Wind speed", "value": "wind_speed_ms"},
                                      {"label": "Power", "value": "power_mwh"}],
                             value="wind_speed_ms", clearable=False), md=5),
        dbc.Col(dcc.Dropdown(id="s3-y-dd",
                             options=[{"label": "Grid price", "value": "grid_price_dkk"},
                                      {"label": "Downtime", "value": "downtime_hours"}],
                             value="grid_price_dkk", clearable=False), md=5),
        dbc.Col(dcc.Checklist(id="s3-trend-check",
                              options=[{"label": " Trend", "value": "trend"}],
                              value=[], className="small mt-2"), md=2),
    ], className="mb-2"),
    dcc.Graph(id="s3-scatter", config={"displayModeBar": False}),
]))

# Sections sit side by side (md=4 each), not stacked full-width — that's what keeps
# the whole dashboard inside one screen.
app.layout = dbc.Container([
    html.H4("Vindkraft Nord — Operations Monitor", className="my-2"),
    dcc.Store(id="filtered"),   # holds the shared-controls' filtered rows, read by every section
    shared_controls,
    html.Hr(className="my-2"),
    kpi_row,
    html.Div(className="my-2"),
    dbc.Row([
        dbc.Col(section1, md=4),
        dbc.Col(section2, md=4),
        dbc.Col(section3, md=4),
    ], className="g-3"),
], fluid=True)


# --- filter callback: multi-input -> dcc.Store ------------------------------
@callback(
    Output("filtered", "data"),
    Input("farm-check", "value"),
    Input("window-dd", "value"),
)
def filter_data(sel_farms, window):
    sel_farms = sel_farms or []
    d = farms_df.loc[farms_df["farm"].isin(sel_farms)]
    days = WINDOWS[window]
    if days is not None:
        cutoff = MAX_DATE - pd.Timedelta(days=days)
        d = d.loc[d["date"] > cutoff]
    return df_to_store(d)


# --- Section 1 ---------------------------------------------------------------
@callback(
    Output("kpi-total-power", "children"),
    Output("kpi-avg-turbines", "children"),
    Output("kpi-top-farm", "children"),
    Output("s1-graph", "figure"),
    Input("filtered", "data"),
    Input("s1-plot-dd", "value"),
)
def render_section1(data, metric):
    d = df_from_store(data)
    if d.empty:
        return "–", "–", "–", style_chart(px.line(title="No data for this selection"))

    total_power = d["power_mwh"].sum()
    avg_turbines = d["turbines_online"].mean()
    top_farm = d.groupby("farm")["power_mwh"].sum().idxmax()

    label = "Power (MWh)" if metric == "power_mwh" else "Turbines online"
    daily = d.groupby(["date", "farm"], as_index=False)[metric].sum() \
        if metric == "power_mwh" else d.groupby(["date", "farm"], as_index=False)[metric].mean()

    # one highlighted color (the top-producing farm), the rest in neutral grey —
    # a pre-attentive highlight instead of a same-weight legend for every farm
    color_map = {f: (HIGHLIGHT if f == top_farm else GREY) for f in FARMS}
    takeaway = f"{top_farm} leads on {label.split(' (')[0].lower()}"
    fig = px.line(daily, x="date", y=metric, color="farm",
                  color_discrete_map=color_map,
                  title=takeaway, labels={metric: label, "date": ""})
    style_chart(fig, zero_baseline=True)

    return (f"{total_power:,.0f} MWh", f"{avg_turbines:,.1f}", top_farm, fig)


# --- Section 2 ---------------------------------------------------------------
@callback(
    Output("s2-farm-dd", "options"),
    Output("s2-farm-dd", "value"),
    Input("farm-check", "value"),
)
def update_s2_farm_options(sel_farms):
    sel_farms = sel_farms or []
    options = [{"label": f, "value": f} for f in sel_farms]
    value = sel_farms[0] if sel_farms else None   # None if farm-check is empty — no crash
    return options, value


@callback(
    Output("s2-hist", "figure"),
    Output("s2-summary", "data"),
    Output("s2-summary", "columns"),
    Input("filtered", "data"),
    Input("s2-farm-dd", "value"),
    Input("s2-metric-radio", "value"),
)
def render_section2(data, farm, metric):
    d = df_from_store(data)
    d = d.loc[d["farm"] == farm] if farm else d.iloc[0:0]   # no farm selected -> empty df, not a crash
    label = "Downtime (hours)" if metric == "downtime_hours" else "Wind speed (m/s)"

    if d.empty:
        return style_chart(px.histogram(title="No data for this selection")), [], []

    mean_val = d[metric].mean()
    fig = px.histogram(d, x=metric, title=f"{farm}: {label} typically near {mean_val:,.1f}",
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

    labels = {"wind_speed_ms": "Wind speed (m/s)", "power_mwh": "Power (MWh)",
              "grid_price_dkk": "Grid price (DKK/MWh)", "downtime_hours": "Downtime (hours)"}
    # status is a category, not a magnitude — color here separates groups, no
    # single "leading" one to highlight, so all three statuses keep distinct colors
    trendline = "ols" if trend_selected else None
    fig = px.scatter(d, x=x, y=y, color="status", trendline=trendline,
                     title=f"{labels[y]} vs {labels[x]}",
                     labels={x: labels[x], y: labels[y]})
    style_chart(fig)  # not zero-baselined: a correlation plot reads relationship, not magnitude
    return fig


if __name__ == "__main__":
    app.run(debug=True)
