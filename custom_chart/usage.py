import custom_chart
from dash import Dash, callback, html, Input, Output

# a tiny tree to try the component alone
sample = {
    "name": "Superstore",
    "children": [
        {"name": "Furniture", "children": [
            {"name": "Tables", "sales": 206966, "profit": -17725},
            {"name": "Chairs", "sales": 328449, "profit": 26590},
        ]},
        {"name": "Technology", "children": [
            {"name": "Phones", "sales": 330007, "profit": 44516},
            {"name": "Copiers", "sales": 149528, "profit": 55618},
        ]},
    ],
}

app = Dash(__name__)

app.layout = html.Div([
    custom_chart.CustomChartComp(id='tree', data=sample, height=300),
    html.Div(id='output')
])


@callback(Output('output', 'children'), Input('tree', 'selected'))
def display_output(selected):
    return 'You selected: {}'.format(selected)


if __name__ == '__main__':
    app.run(debug=True)
