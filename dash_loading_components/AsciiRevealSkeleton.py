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


class AsciiRevealSkeleton(Component):
    """An AsciiRevealSkeleton component.
AsciiRevealSkeleton -- Dash wrapper for ascii-reveal's `AsciiSkeleton`: a
placeholder drawn in glyphs that reserves the space content will take.
Plain HTML and CSS with a shimmer band swept across it on a small canvas.

`lines` and `widths` shape a paragraph; `rows`, `width`, `height` and
`circle` make a block for an image or an avatar. `color` is CSS `color`:
the glyphs paint in `currentColor`. Use it on its own, or as the first
content of a dlc.ascii_reveal.Reveal, which leaves it alone and decodes
whatever replaces it.

Keyword arguments:

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- animate (boolean; optional):
    False drops the shimmer and leaves a still pattern, the cheapest
    option for long lists. Default True.

- circle (boolean; optional):
    Round the block, for an avatar.

- className (string; optional):
    CSS class applied to the skeleton.

- color (string; optional):
    Any CSS color for the glyphs. Unset, they take `--ascii-skeleton`
    or the text color of the page.

- height (string | number; optional):
    Block height, a CSS length or pixels. Used with `rows`.

- lines (number; optional):
    How many text lines to draw. Default 3.

- rows (number; optional):
    Draw one block of this many glyph rows (an image, avatar or chart)
    instead of text lines.

- seed (number; optional):
    Seed for the glyph pattern, so neighbouring skeletons differ.
    Default 1.

- variant (a value equal to: 'dither', 'scan', 'braille', 'terminal'; optional):
    Glyph style: \"dither\" (shaded blocks, the default), \"scan\"
    (dots with a band of dense glyphs, matching the \"decode\"
    reveal), \"braille\" (fine dots) or \"terminal\" (0s and 1s lit in
    `--ascii-accent`).

- width (string | number; optional):
    Block width, a CSS length or pixels. Used with `rows`.

- widths (list of string | numbers; optional):
    Line widths, cycled: CSS lengths or pixel numbers. Defaults to a
    natural paragraph shape (100%, 94%, 72%, 88%, 60%)."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'AsciiRevealSkeleton'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        variant: typing.Optional[Literal["dither", "scan", "braille", "terminal"]] = None,
        lines: typing.Optional[NumberType] = None,
        widths: typing.Optional[typing.Sequence[typing.Union[str, NumberType]]] = None,
        rows: typing.Optional[NumberType] = None,
        width: typing.Optional[typing.Union[str, NumberType]] = None,
        height: typing.Optional[typing.Union[str, NumberType]] = None,
        circle: typing.Optional[bool] = None,
        seed: typing.Optional[NumberType] = None,
        animate: typing.Optional[bool] = None,
        color: typing.Optional[str] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'animate', 'circle', 'className', 'color', 'height', 'lines', 'rows', 'seed', 'style', 'variant', 'width', 'widths']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'animate', 'circle', 'className', 'color', 'height', 'lines', 'rows', 'seed', 'style', 'variant', 'width', 'widths']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(AsciiRevealSkeleton, self).__init__(**args)

setattr(AsciiRevealSkeleton, "__init__", _explicitize_args(AsciiRevealSkeleton.__init__))
