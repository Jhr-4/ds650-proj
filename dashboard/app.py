from dash import Dash, html, dcc, Input, Output, State, no_update
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from custom_chart import CustomChartComp

import base64
import io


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

    html.Div("No CSV file uploaded yet.", id="upload-status", role="status"),

    dcc.Store(id="dataset", storage_type="memory"),

    html.Div([
        html.Div([
            dcc.Graph(id="line-chart"),
        ], id="vis-1", className="chartPanel"),

        html.Div([
            # Add Plotly comp here
        ], id="vis-2", className="chartPanel"),

        html.Div([
            # Add Plotly comp here
        ], id="vis-3", className="chartPanel"),

        html.Div([
            html.H2("Custom Dash Component"),
            CustomChartComp(
                id="custom-chart",
                label="Test Custom Component",
                value="Hello World!"
            )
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

        # validate required columns
        file_cols = [
            "Row ID", "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID", "Customer Name", "Segment","Country", "City", "State", "Postal Code", "Region", "Product ID", "Category", "Sub-Category", "Product Name", "Sales", "Quantity", "Discount", "Profit"
            ]

        missing_columns = []

        for col in file_cols:
            if col not in df.columns:
                missing_columns.append(col)

        if missing_columns:
            return (no_update, f"Missing file columns: {', '.join(missing_columns)}")

        original_rows = len(df)

        # PREPROCESSING
        
        # convert numerical & date cols to correct format
        numeric_cols = ["Sales", "Quantity", "Discount", "Profit"]

        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")


        df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
        df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")

        #remove missing cols
        df = df.dropna(subset=file_cols)

        if df.empty:
            return (no_update, "The dataset is empty after cleaning.")

        # Derived attributes
        df["Order Year"] = df["Order Date"].dt.year

        return (
            df.to_json(orient="split", date_format="iso"),
            f"Successfully uploaded '{filename}', ({len(df)} rows loaded, {original_rows - len(df)} rows removed)"
        )

    except Exception as e:
        return no_update, f"Error loading file: {str(e)}"

#================================================
# Line Chart Logic 
#================================================
@app.callback(
    Output("line-chart", "figure"),
    Input("dataset", "data"),
    prevent_initial_call=True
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
        markers=True,
        title="Central Region's Profit Fell More Than Half In 2017"
    )
    fig.update_layout(title_x=0.5)

    return fig


if __name__ == "__main__":
    app.run(debug=True)
