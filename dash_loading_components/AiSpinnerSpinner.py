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


class AiSpinnerSpinner(Component):
    """An AiSpinnerSpinner component.


Keyword arguments:

- children (a list of or a singular dash component, string or number; optional):
    Nested content. Dash Loading uses this when the spinner wraps
    children; it is rendered after the canvas.

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- aria_label (string; optional):
    Accessible name on the canvas. Defaults to \"Assistant is \" plus
    the state.

- className (string; optional):
    CSS class applied to the outer wrapper.

- color (string; optional):
    CSS colour used as ink in any theme. Leave unset for the library's
    own palette (theme-based ink). Empty string is treated as unset.

- decorative (boolean; optional):
    Hide the spinner from assistive technology when nearby text
    already names the activity.

- loading_state (dict; optional):
    Dash loading state, so this component can be used with
    dcc.Loading.

    `loading_state` is a dict with keys:

    - is_loading (boolean; optional)

    - prop_name (string; optional)

    - component_name (string; optional)

- paused (boolean; optional):
    Upstream pause flag. When `playing` is set and `paused` is not,
    paused = !playing. An explicit `paused` wins.

- playing (boolean; optional):
    Set to False to freeze the animation on its current frame.

- rate (number; optional):
    Relative tempo: 1.0 is the state's own tempo, 2.0 twice as fast.
    Mapped to upstream speed = rate. Leave unset to keep the default.

- set (a value equal to: 'matrix', 'bars', 'dial', 'strokes', 'blob', 'quad', 'glyph', 'hive', 'halo', 'bounce', 'facet', 'eyes', 'sprout', 'tide', 'goo', 'pond', 'cards', 'mochi', 'ribbon', 'bloom', 'dust', 'flock', 'moire', 'tunnel', 'pendulum', 'spiro', 'worm', 'glitch', 'domino', 'ridge', 'halftone', 'coil', 'kaleido', 'wire', 'ferro', 'harp', 'comet', 'galaxy', 'knot', 'swirl', 'cells', 'drip', 'burst', 'truchet', 'iso', 'gyro', 'spark', 'jelly', 'fizz', 'cloth', 'globe', 'fold', 'sand', 'bokeh', 'smoke', 'field', 'chain', 'flame', 'aurora', 'twister', 'radar', 'pulse', 'plexus', 'marble', 'helix', 'aura', 'shatter', 'confetti', 'dash', 'ricochet', 'stamp', 'rev'; optional):
    Style set id. One of the 72 canvas styles (e.g. \"galaxy\",
    \"matrix\", \"knot\"). Defaults to \"matrix\". Callbacks can drive
    this live.

- size (number; optional):
    Square canvas side in CSS pixels. Any size is valid; below 32 each
    set switches to its coarser compact design. Default 64.

- speed (number; optional):
    Upstream tempo multiplier. 1 = normal speed. Prefer `rate` for the
    common contract; an explicit `speed` wins over `rate`.

- start_at (number; optional):
    Animation time in seconds. When paused, the spinner shows this
    frame. Unset follows the shared clock.

- state (a value equal to: 'working', 'searching', 'solving', 'listening', 'connecting', 'weaving', 'composing', 'breathing', 'shaping'; optional):
    Which AI-activity animation to show: \"working\", \"searching\",
    \"solving\", \"listening\", \"connecting\", \"weaving\",
    \"composing\", \"breathing\" or \"shaping\". Defaults to
    \"working\". Callbacks can drive this live.

- theme (a value equal to: 'auto', 'light', 'dark'; optional):
    Ink source: \"auto\" uses the canvas CSS color (follows the page),
    \"light\" and \"dark\" use a fixed ink. `color` overrides this
    when set. Default \"auto\"."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'AiSpinnerSpinner'
    LoadingState = TypedDict(
        "LoadingState",
            {
            "is_loading": NotRequired[bool],
            "prop_name": NotRequired[str],
            "component_name": NotRequired[str]
        }
    )


    def __init__(
        self,
        children: typing.Optional[ComponentType] = None,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        loading_state: typing.Optional["LoadingState"] = None,
        set: typing.Optional[Literal["matrix", "bars", "dial", "strokes", "blob", "quad", "glyph", "hive", "halo", "bounce", "facet", "eyes", "sprout", "tide", "goo", "pond", "cards", "mochi", "ribbon", "bloom", "dust", "flock", "moire", "tunnel", "pendulum", "spiro", "worm", "glitch", "domino", "ridge", "halftone", "coil", "kaleido", "wire", "ferro", "harp", "comet", "galaxy", "knot", "swirl", "cells", "drip", "burst", "truchet", "iso", "gyro", "spark", "jelly", "fizz", "cloth", "globe", "fold", "sand", "bokeh", "smoke", "field", "chain", "flame", "aurora", "twister", "radar", "pulse", "plexus", "marble", "helix", "aura", "shatter", "confetti", "dash", "ricochet", "stamp", "rev"]] = None,
        state: typing.Optional[Literal["working", "searching", "solving", "listening", "connecting", "weaving", "composing", "breathing", "shaping"]] = None,
        size: typing.Optional[NumberType] = None,
        theme: typing.Optional[Literal["auto", "light", "dark"]] = None,
        color: typing.Optional[str] = None,
        speed: typing.Optional[NumberType] = None,
        paused: typing.Optional[bool] = None,
        start_at: typing.Optional[NumberType] = None,
        aria_label: typing.Optional[str] = None,
        decorative: typing.Optional[bool] = None,
        rate: typing.Optional[NumberType] = None,
        playing: typing.Optional[bool] = None,
        **kwargs
    ):
        self._prop_names = ['children', 'id', 'aria_label', 'className', 'color', 'decorative', 'loading_state', 'paused', 'playing', 'rate', 'set', 'size', 'speed', 'start_at', 'state', 'style', 'theme']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['children', 'id', 'aria_label', 'className', 'color', 'decorative', 'loading_state', 'paused', 'playing', 'rate', 'set', 'size', 'speed', 'start_at', 'state', 'style', 'theme']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args if k != 'children'}

        super(AiSpinnerSpinner, self).__init__(children=children, **args)

setattr(AiSpinnerSpinner, "__init__", _explicitize_args(AiSpinnerSpinner.__init__))
