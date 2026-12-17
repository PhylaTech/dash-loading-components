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


class WithiconsMorph(Component):
    """A WithiconsMorph component.
WithiconsMorph -- Dash wrapper for @withicons/loaders' Morph: one looping
SVG that turns each item into the next while something loads.

A plain item name is a library icon that upstream fetches at runtime from
cdn.jsdelivr.net (the icons are not in the bundle). "loader:<name>" puts one
of the bundled loaders in the chain and needs no network.
`rate` maps to upstream `speed`; `playing` to `paused = !playing`.

Keyword arguments:

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- className (string; optional):
    CSS class applied to the outer wrapper.

- color (string; optional):
    Ink colour, any CSS colour. Unset keeps currentColor.

- effect (a value equal to: 'bloom', 'spin', 'flip', 'slide-up', 'slide-left', 'drop', 'zoom', 'fade'; default 'bloom'):
    How one item turns into the next. Default \"bloom\".

- hold (number; optional):
    Seconds each item is held before the next turn. Upstream default
    if unset.

- items (list of strings | string; default ['file', 'cloud-upload', 'check-circle']):
    The sequence, as a list of strings (or one comma-separated
    string). A plain name such as \"file\" or \"cloud-upload\" is a
    library icon, fetched at runtime from cdn.jsdelivr.net.
    \"loader:<name>\" (e.g. \"loader:spinner\") puts a bundled loader
    in the chain, offline.

- label (string; optional):
    Accessible name. Default \"Loading\"; an empty string marks it
    decorative.

- paused (boolean; optional):
    Upstream pause flag. An explicit `paused` wins over `playing`.

- playing (boolean; optional):
    Set to False to freeze the animation.

- rate (number; optional):
    Relative tempo: 1.0 as designed, 2.0 twice as fast. Mapped to
    upstream speed.

- size (number; default 48):
    Square side in CSS pixels. Default 48.

- speed (number; optional):
    Upstream tempo multiplier. An explicit `speed` wins over `rate`.

- variant (a value equal to: 'line', 'duo', 'sketch', 'pixel'; default 'line'):
    Art style: \"line\" (default), \"duo\", \"sketch\" or \"pixel\"."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'WithiconsMorph'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        items: typing.Optional[typing.Union[typing.Sequence[str], str]] = None,
        effect: typing.Optional[Literal["bloom", "spin", "flip", "slide-up", "slide-left", "drop", "zoom", "fade"]] = None,
        hold: typing.Optional[NumberType] = None,
        variant: typing.Optional[Literal["line", "duo", "sketch", "pixel"]] = None,
        size: typing.Optional[NumberType] = None,
        color: typing.Optional[str] = None,
        speed: typing.Optional[NumberType] = None,
        paused: typing.Optional[bool] = None,
        label: typing.Optional[str] = None,
        rate: typing.Optional[NumberType] = None,
        playing: typing.Optional[bool] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'className', 'color', 'effect', 'hold', 'items', 'label', 'paused', 'playing', 'rate', 'size', 'speed', 'style', 'variant']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'className', 'color', 'effect', 'hold', 'items', 'label', 'paused', 'playing', 'rate', 'size', 'speed', 'style', 'variant']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(WithiconsMorph, self).__init__(**args)

setattr(WithiconsMorph, "__init__", _explicitize_args(WithiconsMorph.__init__))
