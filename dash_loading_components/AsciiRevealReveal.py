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


class AsciiRevealReveal(Component):
    """An AsciiRevealReveal component.
AsciiRevealReveal -- Dash wrapper for ascii-reveal's `AsciiReveal`: wrap any
layout, and while it loads the text, images, canvases and videos inside
scramble into ASCII glyphs, then decode back into place. The effect is one
canvas drawn above the real content, so nothing shifts and screen readers
keep reading the real text.

Left unset, `loading` follows Dash: it is true while a callback is updating
a component inside this one (or this one's own `children`), the way
dcc.Loading decides. Set `loading` to drive it yourself.

Mark children with `data-ascii`: "surface" for cards and panels, "fade" for
buttons and chips, "media" to draw any element as a glyph texture, "skip"
to leave a subtree alone. Colors and font are CSS custom properties read
from this wrapper, so set them in `style`: `--ascii-accent`,
`--ascii-glyph`, `--ascii-flash`, `--ascii-mascot`, `--ascii-font`,
`--ascii-surface`.

`rate` maps to upstream `speed` (both multiply the tempo). There is no
`size`, `color` or `playing`: the effect takes its geometry and ink from
the content it covers, and it runs once per load rather than looping.

Keyword arguments:

- children (a list of or a singular dash component, string or number; optional):
    The content that scrambles and decodes.

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- className (string; optional):
    CSS class applied to the wrapper.

- delay_show (number; optional):
    Milliseconds loading must last before the content scrambles out,
    so a fast callback leaves it alone. Default 0.

- duration (a value equal to: 'fast', 'cinematic'; optional):
    \"fast\" (the default) makes data readable about 400 ms after it
    lands; \"cinematic\" is the slower, showier wave.

- fallback (boolean; optional):
    When frames run long, finish at once and fade for the next 10 s
    instead of stuttering. Default True.

- lazy (boolean; optional):
    Decode sections below the fold as they scroll into view rather
    than all at once. Default True.

- loading (boolean; optional):
    True scrambles the content out and shows a glyph shimmer; back to
    False decodes the new content into place. Unset (the default)
    follows Dash: loading while a callback is updating anything inside
    this component, or its own `children`.

- mascot (string; optional):
    An animated ASCII mascot instead of the shimmer while loading:
    \"spider\", \"ghost\", \"pumpkin\", \"bat\", an SVG URL, or SVG
    markup.

- origin (dict; optional):
    Where the wave starts: \"center\" (the default), \"top-left\",
    \"pointer\" (the last pointer position) or {\"x\": ..., \"y\":
    ...} in viewport pixels.

    `origin` is a a value equal to: 'center', 'top-left', 'pointer' |
    dict with keys:

    - x (number; required)

    - y (number; required)

- preset (a value equal to: 'decode', 'dither', 'terminal', 'blueprint'; optional):
    Glyph set, timing and image style: \"decode\" (the default, light
    glyphs condensing to dense ones), \"dither\" (block shading,
    images in their own colors), \"terminal\" (a cursor leads each
    character) or \"blueprint\" (line glyphs in the accent color).

- rate (number; optional):
    Relative tempo: 1.0 is the effect's own tempo, 2.0 twice as fast.
    Mapped to upstream speed = rate. Leave unset to keep the default.

- reveal_on_mount (boolean; optional):
    Decode the content once when the component mounts. Default True.

- selector (string; optional):
    Only animate content inside elements matching this CSS selector.

- shimmer (boolean; optional):
    Show the glyph shimmer while loading. Default True.

- speed (number; optional):
    Upstream playback multiplier on top of `duration`: 2 is twice as
    fast. Prefer `rate` for the common contract; an explicit `speed`
    wins."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'AsciiRevealReveal'
    Origin = TypedDict(
        "Origin",
            {
            "x": NumberType,
            "y": NumberType
        }
    )


    def __init__(
        self,
        children: typing.Optional[ComponentType] = None,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        loading: typing.Optional[bool] = None,
        delay_show: typing.Optional[NumberType] = None,
        preset: typing.Optional[Literal["decode", "dither", "terminal", "blueprint"]] = None,
        duration: typing.Optional[Literal["fast", "cinematic"]] = None,
        speed: typing.Optional[NumberType] = None,
        origin: typing.Optional[typing.Union[Literal["center", "top-left", "pointer"], "Origin"]] = None,
        selector: typing.Optional[str] = None,
        reveal_on_mount: typing.Optional[bool] = None,
        shimmer: typing.Optional[bool] = None,
        mascot: typing.Optional[str] = None,
        lazy: typing.Optional[bool] = None,
        fallback: typing.Optional[bool] = None,
        rate: typing.Optional[NumberType] = None,
        **kwargs
    ):
        self._prop_names = ['children', 'id', 'className', 'delay_show', 'duration', 'fallback', 'lazy', 'loading', 'mascot', 'origin', 'preset', 'rate', 'reveal_on_mount', 'selector', 'shimmer', 'speed', 'style']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['children', 'id', 'className', 'delay_show', 'duration', 'fallback', 'lazy', 'loading', 'mascot', 'origin', 'preset', 'rate', 'reveal_on_mount', 'selector', 'shimmer', 'speed', 'style']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args if k != 'children'}

        super(AsciiRevealReveal, self).__init__(children=children, **args)

setattr(AsciiRevealReveal, "__init__", _explicitize_args(AsciiRevealReveal.__init__))
