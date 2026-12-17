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


class AgentOrbsOrb(Component):
    """An AgentOrbsOrb component.


Keyword arguments:

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- className (string; optional):
    CSS class applied to the outer wrapper.

- color (string; optional):
    Any CSS color for the orb. Upstream draws in `currentColor`, so
    unset it inherits the text color of the page.

- density (number; optional):
    How many dots, as a multiple of the tuned count. 1 (default) is
    the tuned look.

- direction (a value equal to: 'right', 'up-right', 'up', 'up-left', 'left', 'down-left', 'down', 'down-right'; optional):
    Where the \"using\" state clicks, or which way its \"scroll\"
    variant scrolls: \"right\", \"up-right\", \"up\", \"up-left\",
    \"left\", \"down-left\", \"down\" or \"down-right\". Unset goes
    anywhere.

- dot_size (number; optional):
    How big each dot is, as a multiple of the tuned size. 1 (default)
    is the tuned look.

- label (string; optional):
    What screen readers announce, like \"Thinking\". Unset hides the
    orb from them.

- paused (boolean; optional):
    Upstream pause flag. When `playing` is set and `paused` is not,
    paused = !playing. An explicit `paused` wins.

- playing (boolean; optional):
    Set to False to freeze the animation on its current frame.

- rate (number; optional):
    Relative tempo: 1.0 is the orb's own tempo, 2.0 twice as fast.
    Mapped to upstream speed = rate. Leave unset to keep the default.

- render (a value equal to: 'circles', 'dashes', 'squares', 'crosses', 'mesh', 'halftone', 'lines', 'verticalLines'; optional):
    How the dots are drawn: \"circles\" (the default), \"dashes\",
    \"squares\", \"crosses\", \"mesh\", \"halftone\", \"lines\" or
    \"verticalLines\". Not every state suits every shape or render.

- shape (a value equal to: 'sphere', 'cube', 'octahedron', 'tetrahedron', 'torus'; optional):
    The form the dots sit on: \"sphere\" (the default), \"cube\",
    \"octahedron\", \"tetrahedron\" or \"torus\".

- size (number; optional):
    Width and height in px. Upstream tunes every orb to read at 20.
    Default 20.

- speed (number; optional):
    Upstream tempo multiplier: 1 is as designed. Prefer `rate` for the
    common contract; an explicit `speed` wins over `rate`.

- state (a value equal to: 'idle', 'working', 'reasoning', 'searching', 'background', 'using', 'retrying', 'compacting', 'waiting'; optional):
    What the agent is doing: \"idle\", \"working\", \"reasoning\",
    \"searching\", \"background\", \"using\", \"retrying\",
    \"compacting\" or \"waiting\". Defaults to \"idle\".

- tilt (number; optional):
    How far the orb is seen from above, in degrees: 0 side on, 90
    straight down. Upstream default 20. The flat renders (halftone,
    lines, verticalLines) ignore it.

- variant (a value equal to: 'default', 'blink', 'gyro', 'twins', 'lighthouse', 'spiral', 'surge', 'squeeze', 'fuse', 'tap', 'scroll', 'type', 'zoom', 'snap', 'record'; optional):
    Which look of the state; \"default\" is the state's own. idle:
    blink. working: gyro. reasoning: twins. searching: lighthouse.
    background: spiral. retrying: surge. compacting: squeeze, fuse.
    using: tap, scroll, type, zoom, snap, record. waiting has none."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'AgentOrbsOrb'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        state: typing.Optional[Literal["idle", "working", "reasoning", "searching", "background", "using", "retrying", "compacting", "waiting"]] = None,
        variant: typing.Optional[Literal["default", "blink", "gyro", "twins", "lighthouse", "spiral", "surge", "squeeze", "fuse", "tap", "scroll", "type", "zoom", "snap", "record"]] = None,
        size: typing.Optional[NumberType] = None,
        speed: typing.Optional[NumberType] = None,
        paused: typing.Optional[bool] = None,
        color: typing.Optional[str] = None,
        shape: typing.Optional[Literal["sphere", "cube", "octahedron", "tetrahedron", "torus"]] = None,
        render: typing.Optional[Literal["circles", "dashes", "squares", "crosses", "mesh", "halftone", "lines", "verticalLines"]] = None,
        density: typing.Optional[NumberType] = None,
        dot_size: typing.Optional[NumberType] = None,
        tilt: typing.Optional[NumberType] = None,
        direction: typing.Optional[Literal["right", "up-right", "up", "up-left", "left", "down-left", "down", "down-right"]] = None,
        label: typing.Optional[str] = None,
        rate: typing.Optional[NumberType] = None,
        playing: typing.Optional[bool] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'className', 'color', 'density', 'direction', 'dot_size', 'label', 'paused', 'playing', 'rate', 'render', 'shape', 'size', 'speed', 'state', 'style', 'tilt', 'variant']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'className', 'color', 'density', 'direction', 'dot_size', 'label', 'paused', 'playing', 'rate', 'render', 'shape', 'size', 'speed', 'state', 'style', 'tilt', 'variant']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(AgentOrbsOrb, self).__init__(**args)

setattr(AgentOrbsOrb, "__init__", _explicitize_args(AgentOrbsOrb.__init__))
