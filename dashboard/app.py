from dash import Dash, html, dcc, Input, Output, State, no_update, ctx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from custom_chart import CustomChartComp

import base64
import io
import os


# the superstore file that comes with the repo
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "superstore.csv")


# the map needs two letter state codes, the data has full names
STATE_CODES = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE", "District of Columbia": "DC",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL",
    "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA",
    "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
    "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
    "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR",
    "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD",
    "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA",
    "Washington": "WA", "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}

# number words so the title can say "Ten states" like the tableau draft
NUMBER_WORDS = ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]


def clean_data(df):
    # check the columns, fix the types, drop bad rows, add order year
    file_cols = [
        "Row ID", "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID", "Customer Name", "Segment","Country", "City", "State", "Postal Code", "Region", "Product ID", "Category", "Sub-Category", "Product Name", "Sales", "Quantity", "Discount", "Profit"
        ]

    missing_columns = []

    for col in file_cols:
        if col not in df.columns:
            missing_columns.append(col)

    if missing_columns:
        raise ValueError(f"Missing file columns: {', '.join(missing_columns)}")

    # convert numerical & date cols to correct format
    numeric_cols = ["Sales", "Quantity", "Discount", "Profit"]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")

    # remove rows with missing required values or out of range numbers 
    df = df.dropna(subset=file_cols) # any row with missing values
    df = df[df["Sales"] >= 0] #sales must be non negative
    df = df[df["Quantity"] >= 0] #quant must be non negative & whole number
    df = df[df["Quantity"] % 1 == 0]
    df = df[df["Discount"].between(0, 1)] #discount must be between 0 and 1
    if df.empty:
        raise ValueError("The dataset is empty after cleaning.")

    # Derived attributes
    df["Order Year"] = df["Order Date"].dt.year

    return df


REQ_COLUMNS = [ "Order Year", "Region", "State", "Category", "Sub-Category", "Sales", "Profit", "Discount"]

def encode_dataset(df):
    return df[REQ_COLUMNS].to_json(orient="split")


def decode_dataset(data):
    return pd.read_json(io.StringIO(data), orient="split")


# load the default dataset once on the server
def load_default_data():
    # the page starts with this data until a file is uploaded
    df = pd.read_csv(DATA_PATH, encoding="latin-1")
    df = clean_data(df)
    return decode_dataset(encode_dataset(df))


DEFAULT_DATA = load_default_data() #store default data on server, avoids transferring it b/w  browser & server every callback


def get_dataset(data):
    if data == "default":
        return DEFAULT_DATA
    return decode_dataset(data)


def filter_data(df, region, years, state=None, sub=None):
    # keep only the chosen region and the chosen years
    if region != "All":
        df = df[df["Region"] == region]
    df = df[(df["Order Year"] >= years[0]) & (df["Order Year"] <= years[1])]
    # the clicked state, if there is one
    if state is not None:
        df = df[df["State"] == state]
    # the clicked sub-category, if there is one
    if sub is not None:
        df = df[df["Sub-Category"] == sub]
    return df


def map_title(g):
    # takeaway title for the map: how many states lose money and which loses the most
    losers = g[g["Profit"] < 0].sort_values("Profit")
    if len(g) == 0:
        return "No data in this selection"
    if len(losers) == 0:
        return "No state loses money"
    count = len(losers)
    if count < len(NUMBER_WORDS):
        word = NUMBER_WORDS[count]
    else:
        word = str(count)
    worst = losers.iloc[0]["State"]
    if count == 1:
        return f"{word} state loses money led by {worst}"
    return f"{word} states lose money led by {worst}"


def build_tree(d):
    # turn the table into a nested dict for d3: root > category > sub-category
    g = d.groupby(["Category", "Sub-Category"], as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    categories = []
    for cat, rows in g.groupby("Category"):
        kids = []
        for _, r in rows.iterrows():
            kids.append({"name": r["Sub-Category"], "sales": float(r["Sales"]), "profit": float(r["Profit"])})
        categories.append({"name": cat, "children": kids})
    return {"name": "Superstore", "children": categories}


def tree_title(d):
    # takeaway title for the tree: which sub-categories lose money
    g = d.groupby("Sub-Category", as_index=False)["Profit"].sum()
    neg = g[g["Profit"] < 0].sort_values("Profit")["Sub-Category"].tolist()
    if len(g) == 0:
        return "No data in this selection"
    if len(neg) == 0:
        return "No sub-category loses money"
    if len(neg) == len(g):
        return "Every sub-category loses money"
    if len(neg) == 1:
        return f"Only {neg[0]} loses money"
    return "Only " + ", ".join(neg[:-1]) + " and " + neg[-1] + " lose money"


app = Dash(__name__)
server = app.server

app.layout = html.Div([
    html.H1("Where Superstore should stop discounting"),
    html.P("Click a state to filter every chart. Orange is a loss and blue is a profit."),

    dcc.Upload(
        id="upload-data",
        className="upload-box",
        className_active="upload-box-active",
        children=html.Div(["Drag and drop or select a CSV file"]),
        accept=".csv",
        multiple=False
    ),

    html.Div("Showing the default Superstore data. Upload a CSV to use your own.", id="upload-status", role="status"),

    dcc.Store(id="dataset", storage_type="memory", data="default"),

    # the state clicked on the map, empty when nothing is clicked
    dcc.Store(id="selected-state", storage_type="memory", data=None),

    # these two are set again from the data when the page loads
    html.Div([
        html.Div([
            html.Label("Region"),
            dcc.Dropdown(id="region", options=["All"], value="All", clearable=False),
        ], className="control"),
        html.Div([
            html.Label("Years"),
            dcc.RangeSlider(id="years", min=2014, max=2017, step=1, value=[2014, 2017], marks={2014: "2014", 2017: "2017"}),
        ], className="control"),
    ], className="controls"),

    html.Div([
        html.Div([
            html.H2(id="line-title"),
            dcc.Graph(
                id="line-chart", config={"displayModeBar": False}),  
        ], id="vis-1", className="chartPanel"),

        html.Div([
            html.H2(id="map-title"),
            dcc.Graph(id="map", config={"displayModeBar": False}),
        ], id="vis-2", className="chartPanel"),

        html.Div([
            html.H2("Higher Discounts Generally Means Thinner Margins"),
            dcc.Graph(
                id="scatter-chart", config={"displayModeBar": False}),
        ], id="vis-3", className="chartPanel"),

        html.Div([
            html.H2(id="tree-title"),
            CustomChartComp(id="tree", height=400)
        ], id="vis-4", className="chartPanel"),
    ], className="chartGrid"),
], className="dashboard")

#================================================
# Upload CSV Logic & Preprocessing 
#================================================
@app.callback(
    Output("dataset", "data"),
    Output("upload-status", "children"),
    Input("upload-data", "contents"),
    State("upload-data", "filename"),
    prevent_initial_call=True
)
def upload_file(contents, filename):
    if contents is None:
        return no_update, no_update

    try:
        content_type, content_string = contents.split(",", 1)
        decoded = base64.b64decode(content_string)

        # read CSV
        try:
            df = pd.read_csv(io.BytesIO(decoded), encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(io.BytesIO(decoded), encoding="cp1252")

        # the checks and cleaning are in clean_data
        original_rows = len(df)
        df = clean_data(df)

        return (
            encode_dataset(df),
            f"Successfully uploaded '{filename}', ({len(df)} rows loaded, {original_rows - len(df)} rows removed)"
        )

    except ValueError as e:
        return no_update, str(e)

    except Exception as e:
        return no_update, f"Error loading file: {str(e)}"

#================================================
# Filter Controls
#================================================
@app.callback(
    Output("region", "options"),
    Output("region", "value"),
    Output("years", "min"),
    Output("years", "max"),
    Output("years", "value"),
    Output("years", "marks"),
    Input("dataset", "data")
)
def update_controls(data):
    if data is None:
        return no_update, no_update, no_update, no_update, no_update, no_update

    df = get_dataset(data)

    # the options come from the data, so an uploaded file works too
    regions = ["All"] + sorted(df["Region"].unique())
    first = int(df["Order Year"].min())
    last = int(df["Order Year"].max())

    marks = {}
    for year in range(first, last + 1):
        marks[year] = str(year)

    return regions, "All", first, last, [first, last], marks


#================================================
# Map Click Logic
#================================================
@app.callback(
    Output("selected-state", "data"),
    Output("map", "clickData"),
    Input("map", "clickData"),
    Input("region", "value"),
    Input("years", "value"),
    Input("dataset", "data"),
    State("selected-state", "data"),
    prevent_initial_call=True
)
def pick_state(click, region, years, data, current):
    # region, years and data are only here so a change in them clears the click
    if ctx.triggered_id != "map":
        return None, no_update

    # the click is reset below, so there is nothing to do for that call
    if click is None:
        return no_update, no_update

    state = click["points"][0]["customdata"][0]

    # clicking the same state again clears it
    if state == current:
        return None, None

    # the click is reset so the same state can be clicked again
    return state, None


#================================================
# Tree Click Logic
#================================================
@app.callback(
    Output("tree", "selected"),
    Input("dataset", "data"),
    Input("region", "value"),
    Input("years", "value"),
    Input("selected-state", "data"),
    State("tree", "selected"),
    prevent_initial_call=True
)
def keep_sub_category(data, region, years, state, sub):
    if data is None or sub is None:
        return no_update

    df = get_dataset(data)
    df = filter_data(df, region, years, state)

    # clear the click if that sub-category has no rows left in this selection
    if sub in df["Sub-Category"].values:
        return no_update
    return None


#================================================
# Line Chart Logic 
#================================================
@app.callback(
    Output("line-chart", "figure"),
    Output("line-title", "children"),
    Input("dataset", "data"),
    Input("region", "value"),
    Input("years", "value"),
    Input("selected-state", "data"),
    Input("tree", "selected")
)
def update_line_chart(data, region, years, state, sub):
    if data is None:
        return no_update, no_update

    full = get_dataset(data)
    df = filter_data(full, region, years, state, sub)

    # Calculate total profit per region per year
    filteredData = df.groupby(["Order Year", "Region"], as_index=False)["Profit"].sum()

    fig = px.line(
        filteredData,
        x="Order Year",
        y="Profit",
        color="Region",
        hover_name="Region",
        markers=True,
        template="plotly_white",
    )

    # show whole years on the x axis, like 2016 and not 2,016.2
    fig.update_xaxes(dtick=1, tickformat="d")

    # the takeaway is about Central in 2017, so it only fits when 2016 and 2017 are both shown
    # and nothing is clicked
    if state is None and sub is None and region in ["All", "Central"] and years[0] <= 2016 and years[1] >= 2017:
        title = "Central Region's Profit Fell More Than Half In 2017"
    else:
        # the clicked state and sub-category go into the title
        title = "Profit By Year"
        if state is not None:
            title = f"{title} In {state}"
        if sub is not None:
            title = f"{title} ({sub} only)"

    fig.update_yaxes(title="Profit ($)", tickformat="$,.0f")
    fig.update_traces(hovertemplate="<b>%{hovertext}</b><br><b>Year:</b> %{x}<br><b>Profit:</b> %{y:$,.0f}<extra></extra>")
    fig.update_layout(dragmode=False)

    return fig, title


#================================================
# Map Logic
#================================================
@app.callback(
    Output("map", "figure"),
    Output("map-title", "children"),
    Input("dataset", "data"),
    Input("region", "value"),
    Input("years", "value"),
    Input("selected-state", "data"),
    Input("tree", "selected")
)
def update_map(data, region, years, state, sub):
    if data is None:
        return no_update, no_update

    df = get_dataset(data)
    df = filter_data(df, region, years, sub=sub)

    # total profit per state
    g = df.groupby("State", as_index=False)["Profit"].sum()
    g["StateCode"] = g["State"].map(STATE_CODES)

    if state is not None:
        # draw the clicked state last so the states next to it do not cover its outline
        others = g[g["State"] != state]
        clicked = g[g["State"] == state]
        g = pd.concat([others, clicked])

    # the color range goes from the biggest loss to the biggest profit, with white at zero
    low = min(g["Profit"].min(), 0)
    high = max(g["Profit"].max(), 0)

    if low == 0:
        colors = [[0, "white"], [1, "steelblue"]]
    elif high == 0:
        colors = [[0, "orange"], [1, "white"]]
    else:
        zero_spot = -low / (high - low)
        colors = [[0, "orange"], [zero_spot, "white"], [1, "steelblue"]]

    fig = px.choropleth(
        g,
        locations="StateCode",
        locationmode="USA-states",
        color="Profit",
        scope="usa",
        hover_name="State",
        hover_data={"StateCode": False, "Profit": ":$,.0f"},
        # a click gives back the state name
        custom_data=["State"],
        color_continuous_scale=colors,
        range_color=[low, high]
    )
    fig.update_traces(hovertemplate="%{hovertext}<br>Profit: %{z:$,.0f}<extra></extra>")
    fig.update_layout(height=330, margin=dict(l=0, r=0, t=10, b=0), coloraxis_colorbar=dict(title="Profit ($)"))
    fig.update_layout(dragmode=False)

    if state is not None:
        # a thick black border on the clicked state
        widths = []
        for name in g["State"]:
            if name == state:
                widths.append(3)
            else:
                widths.append(1)
        fig.update_traces(marker_line_color="black", marker_line_width=widths)

    title = map_title(g)
    if sub is not None:
        title = f"{title} ({sub} only)"

    return fig, title


#================================================
# Tree Logic
#================================================
@app.callback(
    Output("tree", "data"),
    Output("tree-title", "children"),
    Input("dataset", "data"),
    Input("region", "value"),
    Input("years", "value"),
    Input("selected-state", "data")
)
def update_tree(data, region, years, state):
    if data is None:
        return no_update, no_update

    df = get_dataset(data)
    df = filter_data(df, region, years, state)

    return build_tree(df), tree_title(df)


#================================================
# Scatter Chart Logic 
#================================================
@app.callback(
    Output("scatter-chart", "figure"),
    Input("dataset", "data"),
    Input("region", "value"),
    Input("years", "value"),
    Input("selected-state", "data"),
    Input("tree", "selected")
)
def update_scatter_chart(data, region, years, state, sub):
    if data is None:
        return no_update

    df = get_dataset(data)
    df = filter_data(df, region, years, state)

    filteredData = df.groupby(["Category", "Sub-Category"], as_index=False).agg({"Sales": "sum","Profit": "sum", "Discount": "mean"})

    filteredData = filteredData[filteredData["Sales"] != 0].copy() #remove rows where no sales

    filteredData["Profit Margin"] = filteredData["Profit"] / filteredData["Sales"]

    fig = px.scatter(
        filteredData,
        x="Discount",
        y="Profit Margin",
        color="Category",
        hover_name="Sub-Category",
        template="plotly_white",
    )

    if sub is not None:
        # a black ring around the clicked sub-category
        picked = filteredData[filteredData["Sub-Category"] == sub]
        fig.add_trace(go.Scatter(
            x=picked["Discount"],
            y=picked["Profit Margin"],
            mode="markers",
            marker=dict(symbol="circle-open", size=18, color="black", line=dict(width=2)),
            showlegend=False,
            hoverinfo="skip"
        ))

    fig.update_xaxes(title="Discount (%)", tickformat=".0%")
    fig.update_yaxes(title="Profit Margin (%)", tickformat=".0%")
    fig.update_layout(dragmode=False)

    return fig

if __name__ == "__main__":
    app.run(debug=True)
