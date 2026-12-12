from dash import Dash, html, dcc
import plotly.express as px
import plotly.graph_objects as go
from custom_chart import CustomChartComp

app = Dash(__name__)

app.layout = html.Div([
    html.H1("DS650 Dashboard"),

    html.H2("Custom Dash Component"),
    CustomChartComp(
        id="custom-chart",
        label="Test Custom Component",
        value="Hello World!"
    )
])

if __name__ == "__main__":
    app.run(debug=True)