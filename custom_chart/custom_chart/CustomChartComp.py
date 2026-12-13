# AUTO GENERATED FILE - DO NOT EDIT

import typing  # noqa: F401
from typing_extensions import TypedDict, NotRequired, Literal # noqa: F401
from dash.development.base_component import Component, _explicitize_args
try:
    from dash.types import NumberType  # noqa: F401
except ImportError:
    # Backwards compatibility for dash<=4.1.0
    if typing.TYPE_CHECKING:
        raise
    NumberType = typing.Union[  # noqa: F401
        typing.SupportsFloat, typing.SupportsInt, typing.SupportsComplex
    ]

ComponentSingleType = typing.Union[str, int, float, Component, None]
ComponentType = typing.Union[
    ComponentSingleType,
    typing.Sequence[ComponentSingleType],
]


class CustomChartComp(Component):
    """A CustomChartComp component.
draws a tree with d3: root > category > sub-category.
leaf color is profit (orange = loss, blue = profit) and leaf size is sales.
click a leaf to select it. the name goes back to dash in the `selected` prop.

Keyword arguments:

- id (string; optional):
    the id used to find this component in dash callbacks.

- data (dict; optional):
    the tree to draw. the root has `children` (categories) and each
    category has `children` (sub-categories). each sub-category needs
    `name`, `sales` and `profit`.

- height (number; default 420):
    height of the chart in pixels.

- selected (string; optional):
    the sub-category that was clicked (None when nothing is selected)."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'custom_chart'
    _type = 'CustomChartComp'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        data: typing.Optional[dict] = None,
        selected: typing.Optional[str] = None,
        height: typing.Optional[NumberType] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'data', 'height', 'selected']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'data', 'height', 'selected']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(CustomChartComp, self).__init__(**args)

setattr(CustomChartComp, "__init__", _explicitize_args(CustomChartComp.__init__))
