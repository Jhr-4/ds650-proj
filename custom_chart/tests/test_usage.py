# simple checks for the python side of the component
# run from the custom_chart folder with: python -m pytest tests
from custom_chart import CustomChartComp

sample = {
    "name": "Superstore",
    "children": [
        {"name": "Furniture", "children": [{"name": "Tables", "sales": 100, "profit": -10}]},
    ],
}


def test_component_keeps_its_props():
    chart = CustomChartComp(id="tree", data=sample, selected="Tables", height=300)
    assert chart.id == "tree"
    assert chart.data["children"][0]["name"] == "Furniture"
    assert chart.selected == "Tables"
    assert chart.height == 300


def test_component_has_the_expected_props():
    chart = CustomChartComp(id="tree")
    assert set(chart.available_properties) == {"id", "data", "height", "selected"}
