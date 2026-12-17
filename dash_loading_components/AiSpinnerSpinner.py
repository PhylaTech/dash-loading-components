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

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- aria_label (string; optional):
    Accessible label on the canvas. Defaults to \"Assistant is
    <state>\".

- className (string; optional):
    CSS class applied to the outer wrapper.

- color (string; optional):
    Any CSS color for the ink. Leave unset to follow `theme`.

- decorative (boolean; optional):
    Hide the canvas from assistive tech when nearby text already names
    it.

- playing (boolean; optional):
    Set to False to freeze the animation on its current frame.

- rate (number; optional):
    Relative tempo: 1.0 is the set's own tempo, 2.0 twice as fast.
    Mapped to upstream speed = rate. Leave unset to keep the default.

- set (a value equal to: 'aura', 'aurora', 'bars', 'blob', 'bloom', 'bokeh', 'bounce', 'burst', 'cards', 'cells', 'chain', 'cloth', 'coil', 'comet', 'confetti', 'dash', 'dial', 'domino', 'drip', 'dust', 'eyes', 'facet', 'ferro', 'field', 'fizz', 'flame', 'flock', 'fold', 'galaxy', 'glitch', 'globe', 'glyph', 'goo', 'gyro', 'halftone', 'halo', 'harp', 'helix', 'hive', 'iso', 'jelly', 'kaleido', 'knot', 'marble', 'matrix', 'mochi', 'moire', 'pendulum', 'plexus', 'pond', 'pulse', 'quad', 'radar', 'rev', 'ribbon', 'ricochet', 'ridge', 'sand', 'shatter', 'smoke', 'spark', 'spiro', 'sprout', 'stamp', 'strokes', 'swirl', 'tide', 'truchet', 'tunnel', 'twister', 'wire', 'worm'; optional):
    Which of the 72 style sets to draw, by its id: \"aura\",
    \"aurora\", \"bars\", \"galaxy\", \"pulse\" and so on (see
    `dlc.ai_spinner.SET_NAMES`). Defaults to \"matrix\".

- size (number; optional):
    Square canvas side in CSS pixels. Below 32 each set switches to
    its own coarser compact design. Default 64.

- start_at (number; optional):
    Animation time in seconds shown while paused, and where playback
    resumes from. Unset follows upstream's shared clock.

- state (a value equal to: 'working', 'searching', 'solving', 'listening', 'connecting', 'weaving', 'composing', 'breathing', 'shaping'; optional):
    What the AI is doing: \"working\", \"searching\", \"solving\",
    \"listening\", \"connecting\", \"weaving\", \"composing\",
    \"breathing\" or \"shaping\". Defaults to \"working\".

- theme (a value equal to: 'auto', 'light', 'dark'; optional):
    Ink when no `color` is given: \"auto\" uses the canvas's CSS
    `color` (so it follows the page), \"light\" or \"dark\" pin it.
    Default \"auto\"."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'AiSpinnerSpinner'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        set: typing.Optional[Literal["aura", "aurora", "bars", "blob", "bloom", "bokeh", "bounce", "burst", "cards", "cells", "chain", "cloth", "coil", "comet", "confetti", "dash", "dial", "domino", "drip", "dust", "eyes", "facet", "ferro", "field", "fizz", "flame", "flock", "fold", "galaxy", "glitch", "globe", "glyph", "goo", "gyro", "halftone", "halo", "harp", "helix", "hive", "iso", "jelly", "kaleido", "knot", "marble", "matrix", "mochi", "moire", "pendulum", "plexus", "pond", "pulse", "quad", "radar", "rev", "ribbon", "ricochet", "ridge", "sand", "shatter", "smoke", "spark", "spiro", "sprout", "stamp", "strokes", "swirl", "tide", "truchet", "tunnel", "twister", "wire", "worm"]] = None,
        state: typing.Optional[Literal["working", "searching", "solving", "listening", "connecting", "weaving", "composing", "breathing", "shaping"]] = None,
        size: typing.Optional[NumberType] = None,
        theme: typing.Optional[Literal["auto", "light", "dark"]] = None,
        color: typing.Optional[str] = None,
        rate: typing.Optional[NumberType] = None,
        playing: typing.Optional[bool] = None,
        start_at: typing.Optional[NumberType] = None,
        decorative: typing.Optional[bool] = None,
        aria_label: typing.Optional[str] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'aria_label', 'className', 'color', 'decorative', 'playing', 'rate', 'set', 'size', 'start_at', 'state', 'style', 'theme']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'aria_label', 'className', 'color', 'decorative', 'playing', 'rate', 'set', 'size', 'start_at', 'state', 'style', 'theme']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(AiSpinnerSpinner, self).__init__(**args)

setattr(AiSpinnerSpinner, "__init__", _explicitize_args(AiSpinnerSpinner.__init__))
