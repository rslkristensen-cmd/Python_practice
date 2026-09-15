# w38-1 Demo — Dash Concepts (layout, decorator, callback wiring)
#
# Run top-to-bottom (`uv run --project ../../project python concepts_demo.py`).
# Deliberately does NOT start a Dash server: it lets you poke at the *pieces*
# Dash is built from (decorators, component objects, the grid, Input/Output)
# in a plain console.
from pathlib import Path

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Input, Output, dcc, html

# --- 1. A decorator, from scratch --------------------------------------------
# @callback is a decorator. Before trusting it, build one by hand and watch it
# work: a decorator takes a function and returns a (usually enhanced) function.
def announce(func):
    def wrapper(*args, **kwargs):
        print(f"  ...calling {func.__name__}{args}")
        return func(*args, **kwargs)
    return wrapper


@announce
def add(a, b):
    return a + b


print(add(2, 3))          # you call add(2, 3); "wrapper" actually runs first
print(add.__name__)       # "wrapper" -- the decorator swapped the function in

# The @callback pattern you'll write today has the SAME shape, just handed to
# Dash instead of to us: "here's a function - YOU call it for me, when the
# right Input changes." You never call update_graph() yourself in app.py.

# --- 2. Components are just Python objects -----------------------------------
# html.*, dcc.*, dbc.* build a TREE - nothing magic, just nested objects you
# can inspect like any other Python value.
heading = html.H2("Regional Sales Explorer")
dropdown = dcc.Dropdown(id="region-dd", options=["East", "West"], value="East")
graph = dcc.Graph(id="revenue-graph")

print(type(heading), heading.children)
print(type(dropdown), dropdown.id, dropdown.value)
print(type(graph), graph.id)

# Nesting = Python nesting. This IS the layout, just not assigned to
# app.layout yet (that's the only thing that makes it "the page").
tree = dbc.Container([heading, dbc.Row([dbc.Col(dropdown, width=3), dbc.Col(graph, width=9)])])
print(type(tree), len(tree.children))         # a Container holding 2 children

# --- 3. Why every wired component needs an id --------------------------------
# id is just an attribute on the object, like any other. No id -> nothing for
# a callback to grab hold of.
lonely_graph = dcc.Graph()                     # no id given
print(getattr(lonely_graph, "id", None))       # None - a callback can't target this

named_graph = dcc.Graph(id="revenue-graph")
print(named_graph.id)                          # "revenue-graph" - now targetable

# --- 4. The 12-column grid, as arithmetic -------------------------------------
# md=/width= just have to sum to 12 for one clean row; Dash doesn't enforce
# it, so a mismatch silently looks wrong rather than erroring - worth showing.
def check_row(*widths):
    total = sum(widths)
    print(f"  {widths} -> sums to {total}", "(fills the row)" if total == 12 else "(will NOT fill the row cleanly)")

check_row(3, 9)          # the dropdown/graph split from the slides
check_row(4, 4, 4)       # a 3-card KPI row
check_row(7, 5)
check_row(3, 3)          # deliberately wrong - only 6/12, leaves dead space

# --- 5. The KPI card helper, exercised on real data ---------------------------
DATA = Path(__file__).parent / "data" / "sales.csv"
sales = pd.read_csv(DATA, parse_dates=["date"])
regions = sorted(sales["region"].unique())


def kpi_card(title, value):
    """The recurring dbc.Card pattern: a helper function returning one card."""
    return dbc.Card(dbc.CardBody([
        html.Div(title, className="text-muted"),
        html.H3(value, className="mb-0"),
    ]))


total_rev = sales["revenue_kdkk"].sum()
total_units = int(sales["units"].sum())
avg_daily = sales.groupby("date")["revenue_kdkk"].sum().mean()

cards = [
    kpi_card("Total revenue", f"{total_rev:,.0f} kDKK"),
    kpi_card("Total units", f"{total_units:,}"),
    kpi_card("Avg revenue / day", f"{avg_daily:,.0f} kDKK"),
]
for card in cards:
    label = card.children.children[0].children     # Card -> CardBody -> Div -> text
    print(f"  card: {label}")

# --- 6. Theming is one argument, not a rewrite -------------------------------
# external_stylesheets is just a list you pass to Dash(...). Swapping it
# doesn't touch any component you built above - same tree, different look.
print(dbc.themes.BOOTSTRAP)
print(dbc.themes.FLATLY)
print(dbc.themes.DARKLY)
# app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])  # -> restyled app

# --- 7. Input/Output are objects too, and the callback body is plain code ----
# @callback(...) just registers these two objects against a function. We can
# build them and call the function ourselves, exactly as Dash would.
out = Output("revenue-graph", "figure")
inp = Input("region-dd", "value")
print(out.component_id, out.component_property)    # "revenue-graph" "figure"
print(inp.component_id, inp.component_property)     # "region-dd" "value"


def update_graph(region):
    """Same body as app/app.py's callback - no Dash machinery needed to run it."""
    d = sales.loc[sales["region"] == region]
    daily = d.groupby("date", as_index=False)["revenue_kdkk"].sum()
    fig = px.line(daily, x="date", y="revenue_kdkk", title=f"Daily revenue - {region}")
    return fig


for region in regions:
    fig = update_graph(region)                      # calling it ourselves, like Dash would
    print(f"  update_graph({region!r}) -> a {type(fig).__name__} with {len(fig.data)} trace(s)")
