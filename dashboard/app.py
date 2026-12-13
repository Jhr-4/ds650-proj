from dash import Dash, html, dcc, Input, Output, State, no_update
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from custom_chart import CustomChartComp

import base64
import io
import os


# the superstore file that comes with the repo
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "superstore.csv")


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

    #remove missing cols
    df = df.dropna(subset=file_cols)

    if df.empty:
        raise ValueError("The dataset is empty after cleaning.")

    # Derived attributes
    df["Order Year"] = df["Order Date"].dt.year

    return df


def load_default_data():
    # the page starts with this data until a file is uploaded
    df = pd.read_csv(DATA_PATH, encoding="latin-1")
    df = clean_data(df)
    return df.to_json(orient="split", date_format="iso")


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

app.layout = html.Div([
    html.H1("DS650 Dashboard"),

    dcc.Upload(
        id="upload-data",
        className="upload-box",
        className_active="upload-box-active",
        children=html.Div(["Drag and drop or select a CSV file"]),
        accept=".csv",
        multiple=False
    ),

    html.Div("Showing the default Superstore data. Upload a CSV to use your own.", id="upload-status", role="status"),

    dcc.Store(id="dataset", storage_type="memory", data=load_default_data()),

    html.Div([
        html.Div([
            html.H2("Central Region's Profit Fell More Than Half In 2017"),
            dcc.Graph(id="line-chart"),
        ], id="vis-1", className="chartPanel"),

        html.Div([
            # Add Plotly comp here
        ], id="vis-2", className="chartPanel"),

        html.Div([
            html.H2("Higher Discounts Generally Means Thinner Margins"),
            dcc.Graph(id="scatter-chart"),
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
            df.to_json(orient="split", date_format="iso"),
            f"Successfully uploaded '{filename}', ({len(df)} rows loaded, {original_rows - len(df)} rows removed)"
        )

    except ValueError as e:
        return no_update, str(e)

    except Exception as e:
        return no_update, f"Error loading file: {str(e)}"

#================================================
# Line Chart Logic 
#================================================
@app.callback(
    Output("line-chart", "figure"),
    Input("dataset", "data")
)
def update_line_chart(data):
    if data is None:
        return no_update

    df = pd.read_json(io.StringIO(data), orient="split")

    # Calculate total profit per region per year
    filteredData = df.groupby(["Order Year", "Region"], as_index=False)["Profit"].sum()

    fig = px.line(
        filteredData,
        x="Order Year",
        y="Profit",
        color="Region",
        markers=True
    )

    return fig


#================================================
# Tree Logic
#================================================
@app.callback(
    Output("tree", "data"),
    Output("tree-title", "children"),
    Input("dataset", "data")
)
def update_tree(data):
    if data is None:
        return no_update, no_update

    df = pd.read_json(io.StringIO(data), orient="split")

    return build_tree(df), tree_title(df)


#================================================
# Scatter Chart Logic 
#================================================
@app.callback(
    Output("scatter-chart", "figure"),
    Input("dataset", "data")
)
def update_scatter_chart(data):
    if data is None:
        return no_update

    df = pd.read_json(io.StringIO(data), orient="split")

    filteredData = df.groupby(["Category", "Sub-Category"], as_index=False).agg({"Sales": "sum","Profit": "sum", "Discount": "mean"})

    filteredData = filteredData[filteredData["Sales"] != 0].copy() #remove rows where no sales

    filteredData["Profit Margin"] = filteredData["Profit"] / filteredData["Sales"]

    fig = px.scatter(
        filteredData,
        x="Discount",
        y="Profit Margin",
        color="Category",
        size="Sales",
        size_max=20,
        hover_name="Sub-Category",
    )

    return fig

if __name__ == "__main__":
    app.run(debug=True)
