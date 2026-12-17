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


class WithiconsLoader(Component):
    """A WithiconsLoader component.
WithiconsLoader -- Dash wrapper for @withicons/loaders' illustrated SVG
loaders (a small picture in motion, drawn inline and animated with CSS).

`rate` maps to upstream `speed` (both multiply the loader's own tempo) and
`playing` maps to `paused = !playing`. `color` is the ink; unset keeps
currentColor.

Keyword arguments:

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- className (string; optional):
    CSS class applied to the outer wrapper.

- color (string; optional):
    Ink colour, any CSS colour. Unset keeps currentColor.

- label (string; optional):
    Accessible name. Default \"Loading\"; an empty string marks it
    decorative.

- name (a value equal to: 'bars-equalizer', 'chat-typing', 'clock', 'dots-bounce', 'dots-typing', 'dots-wave', 'download', 'grid-pulse', 'hourglass', 'orbit', 'progress-bar', 'refresh', 'ring-dual', 'ripple', 'search-scan', 'spinner', 'spinner-dots', 'spinner-spokes', 'square-flip', 'upload', 'ai-sparkle', 'atom', 'battery-charge', 'blocks-stack', 'book', 'bubbles', 'coffee', 'day-night', 'dna', 'fireflies', 'gears', 'icon-morph', 'infinity', 'ink-drop', 'newton-cradle', 'paper-plane', 'plant-grow', 'radar', 'rocket', 'shape-shift', 'christmas-tree', 'confetti', 'crescent', 'diya', 'fireworks', 'ghost', 'gift', 'hearts', 'lantern', 'snowfall'; default 'spinner'):
    Which illustrated loader to draw, one of the 50 upstream names (20
    common, 20 creative, 10 festival), e.g. \"spinner\", \"coffee\",
    \"newton-cradle\", \"diya\". Defaults to \"spinner\".

- paused (boolean; optional):
    Upstream pause flag. When `playing` is set and `paused` is not,
    paused = !playing. An explicit `paused` wins.

- playing (boolean; optional):
    Set to False to freeze the animation.

- rate (number; optional):
    Relative tempo: 1.0 is the loader's own tempo, 2.0 twice as fast.
    Mapped to upstream speed = rate. Leave unset to keep the default.

- size (number; default 48):
    Square side in CSS pixels. Default 48.

- speed (number; optional):
    Upstream tempo multiplier. 1 = as designed. Prefer `rate` for the
    common contract; an explicit `speed` wins over `rate`.

- variant (a value equal to: 'line', 'duo', 'sketch', 'pixel'; default 'line'):
    Art style. Upstream has 34; this build ships \"line\" (outlined,
    the default), \"duo\", \"sketch\" and \"pixel\" to keep the bundle
    small."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'WithiconsLoader'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        name: typing.Optional[Literal["bars-equalizer", "chat-typing", "clock", "dots-bounce", "dots-typing", "dots-wave", "download", "grid-pulse", "hourglass", "orbit", "progress-bar", "refresh", "ring-dual", "ripple", "search-scan", "spinner", "spinner-dots", "spinner-spokes", "square-flip", "upload", "ai-sparkle", "atom", "battery-charge", "blocks-stack", "book", "bubbles", "coffee", "day-night", "dna", "fireflies", "gears", "icon-morph", "infinity", "ink-drop", "newton-cradle", "paper-plane", "plant-grow", "radar", "rocket", "shape-shift", "christmas-tree", "confetti", "crescent", "diya", "fireworks", "ghost", "gift", "hearts", "lantern", "snowfall"]] = None,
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
        self._prop_names = ['id', 'className', 'color', 'label', 'name', 'paused', 'playing', 'rate', 'size', 'speed', 'style', 'variant']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'className', 'color', 'label', 'name', 'paused', 'playing', 'rate', 'size', 'speed', 'style', 'variant']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(WithiconsLoader, self).__init__(**args)

setattr(WithiconsLoader, "__init__", _explicitize_args(WithiconsLoader.__init__))
