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


class BendayLogo(Component):
    """A BendayLogo component.
BendayLogo -- Dash wrapper for benday: any image halftoned into dots and
animated as a thinking indicator, on a 2D canvas.

`rate` maps to upstream `speed` (speed = rate) and `playing` to
`paused = !playing`. benday takes `currentColor` natively, so an unset
`color` follows the page text color. Images from another origin need CORS
to be rasterized; a same-origin URL or a data URI always works.

Keyword arguments:

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- aria_label (string; optional):
    Accessible label on the canvas. Defaults to \"Thinking...\",
    \"Idle\" or \"Done\" by state.

- bake (dict; optional):
    Options for the in-browser bake of `src`: grid (dots across the
    longest side, default 24), threshold, gamma, maskMode (\"auto\",
    \"alpha\" or \"luma\"), invert, dilate, trim and workingSize.
    Ignored with `dot_map`.

- className (string; optional):
    CSS class applied to the outer wrapper.

- color (string; optional):
    Dot color as any CSS color. Leave unset for \"currentColor\", the
    text color of the page where the loader sits.

- dot_map (dict; optional):
    A pre-baked dot map (the JSON benday's bake produces), drawn
    instead of `src`. Skips the in-browser rasterizing.

- dot_scale (number; optional):
    Dot size against a full-coverage halftone dot; 1 lets solid ink
    paint solid. Default 0.62.

- fit (a value equal to: 'square', 'natural'; optional):
    \"square\" draws in a size by size box; \"natural\" follows the
    image's aspect ratio, which wordmarks need. Default \"square\".

- glow (number; optional):
    Glow radius as a fraction of the dot size; 0 (default) disables
    it.

- padding (number; optional):
    Inset around the mark as a fraction of the box. Default 0.06.

- paused (boolean; optional):
    Upstream pause flag. When `playing` is set and `paused` is not,
    paused = !playing. An explicit `paused` wins.

- playing (boolean; optional):
    Set to False to freeze the animation on its current frame.

- preset (a value equal to: 'contour', 'shimmer', 'ripple', 'breathe', 'scan', 'cascade', 'weave', 'rain', 'swirl', 'orbit', 'comet', 'radar', 'pinwheel', 'beacon', 'flicker', 'wave', 'equalizer', 'resolve', 'scatter', 'magnetic', 'glitch'; optional):
    The motion preset: \"contour\", \"shimmer\", \"ripple\",
    \"breathe\", \"scan\", \"cascade\", \"weave\", \"rain\",
    \"swirl\", \"orbit\", \"comet\", \"radar\", \"pinwheel\",
    \"beacon\", \"flicker\", \"wave\", \"equalizer\", \"resolve\",
    \"scatter\", \"magnetic\" or \"glitch\". Defaults to \"contour\".

- rate (number; optional):
    Relative tempo: 1.0 is normal, 2.0 twice as fast. Mapped to
    upstream speed = rate. Leave unset to keep the default.

- reduced_motion (boolean | a value equal to: 'auto'; optional):
    \"auto\" (default) follows the visitor's prefers-reduced-motion
    setting live; True or False pins it. Reduced motion shows the
    still mark.

- shape (a value equal to: 'circle', 'square', 'diamond'; optional):
    Dot shape: \"circle\", \"square\" or \"diamond\". Default
    \"circle\".

- size (number; optional):
    Rendered size in CSS pixels: the square's side, or the width when
    `fit` is \"natural\". Default 64.

- speed (number; optional):
    Upstream tempo multiplier. Prefer `rate` for the common contract;
    an explicit `speed` wins over `rate`.

- src (string; optional):
    The image to halftone into dots: a URL or a data URI. It is
    rasterized once in the browser, so a URL on another origin needs
    CORS headers. Ignored when `dot_map` is given.

- state (a value equal to: 'thinking', 'idle', 'done'; optional):
    \"thinking\" runs the preset; \"idle\" and \"done\" settle the
    dots back into the crisp mark. Defaults to \"thinking\".

- weight (number; optional):
    How strongly ink coverage drives each dot's painted area, 0 to 1.
    Default 0.5."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'BendayLogo'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        src: typing.Optional[str] = None,
        dot_map: typing.Optional[dict] = None,
        bake: typing.Optional[dict] = None,
        preset: typing.Optional[Literal["contour", "shimmer", "ripple", "breathe", "scan", "cascade", "weave", "rain", "swirl", "orbit", "comet", "radar", "pinwheel", "beacon", "flicker", "wave", "equalizer", "resolve", "scatter", "magnetic", "glitch"]] = None,
        state: typing.Optional[Literal["thinking", "idle", "done"]] = None,
        size: typing.Optional[NumberType] = None,
        fit: typing.Optional[Literal["square", "natural"]] = None,
        color: typing.Optional[str] = None,
        dot_scale: typing.Optional[NumberType] = None,
        shape: typing.Optional[Literal["circle", "square", "diamond"]] = None,
        glow: typing.Optional[NumberType] = None,
        padding: typing.Optional[NumberType] = None,
        weight: typing.Optional[NumberType] = None,
        reduced_motion: typing.Optional[typing.Union[bool, Literal["auto"]]] = None,
        aria_label: typing.Optional[str] = None,
        speed: typing.Optional[NumberType] = None,
        paused: typing.Optional[bool] = None,
        rate: typing.Optional[NumberType] = None,
        playing: typing.Optional[bool] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'aria_label', 'bake', 'className', 'color', 'dot_map', 'dot_scale', 'fit', 'glow', 'padding', 'paused', 'playing', 'preset', 'rate', 'reduced_motion', 'shape', 'size', 'speed', 'src', 'state', 'style', 'weight']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'aria_label', 'bake', 'className', 'color', 'dot_map', 'dot_scale', 'fit', 'glow', 'padding', 'paused', 'playing', 'preset', 'rate', 'reduced_motion', 'shape', 'size', 'speed', 'src', 'state', 'style', 'weight']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(BendayLogo, self).__init__(**args)

setattr(BendayLogo, "__init__", _explicitize_args(BendayLogo.__init__))
