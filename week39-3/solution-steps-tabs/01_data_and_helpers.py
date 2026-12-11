"""Mock exam — BUILD STEP 1/10, TABS LAYOUT (Option B): data, constants, helpers only.

Identical to `../solution-steps/01_data_and_helpers.py` — there's no layout at this
step yet, so grid vs. tabs hasn't come up. No Dash app yet either — no layout, no UI,
nothing to open in a browser. Just the data load, the constants every section will
need, and the 4 small helpers the rest of the build leans on: `df_to_store`/
`df_from_store` (round-tripping a DataFrame through `dcc.Store`), `style_chart` (the
shared chart-declutter pass), and `kpi_card` (one KPI's markup).

Run this one directly (not `app.run` — there's no `app` yet) to sanity-check the
helpers:

    uv run 01_data_and_helpers.py
"""
import io
import pandas as pd
import dash_bootstrap_components as dbc
from dash import html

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


def kpi_card(title, value_id):
    return dbc.Card(dbc.CardBody([html.Div(title),
                                  html.H5(id=value_id)]))


if __name__ == "__main__":
    # No app to run yet — just prove the data loaded and the helpers behave before
    # any UI is built on top of them.
    print(f"{len(rides_df)} rows, zones: {ZONES}")

    sample = rides_df.head()
    roundtripped = df_from_store(df_to_store(sample))
    print("df_to_store/df_from_store round-trip OK:", roundtripped.equals(sample))

    import plotly.express as px
    fig = style_chart(px.line(sample, x="date", y="rides"), zero_baseline=True)
    print("style_chart set height to:", fig.layout.height)
