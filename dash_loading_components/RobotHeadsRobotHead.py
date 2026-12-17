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


class RobotHeadsRobotHead(Component):
    """A RobotHeadsRobotHead component.
RobotHeadsRobotHead -- Dash wrapper for robot-heads' glossy canvas robot.

`rate` maps to upstream `speed` as: speed = rate (both multiply every
animation). `playing` maps to `paused = !playing`.

The canvas reaches past the `size` box (hops, antenna glow, floor shadow),
so the wrapper must not clip it and neighbours need headroom.

Keyword arguments:

- id (string; optional):
    The ID used to identify this component in Dash callbacks.

- antenna (boolean; optional):
    Show the antenna stem and its light. Turn it off for small sizes:
    the head then grows to fill the room. Default True.

- aria_label (string; optional):
    Accessible label on the canvas. Defaults to upstream's state-named
    label.

- className (string; optional):
    CSS class applied to the outer wrapper.

- color (string; optional):
    Colour of the shell. Unset keeps upstream's glossy blue.

- floor_shadow (boolean; optional):
    Draw the soft shadow on the floor under the head. Default True.

- interactive (boolean; optional):
    Follow the pointer with the eyes and head, and hop and spin on a
    click. Default True.

- paused (boolean; optional):
    Upstream pause flag. When `playing` is set and `paused` is not,
    paused = !playing. An explicit `paused` wins.

- playing (boolean; optional):
    Set to False to freeze the animation on its current frame.

- rate (number; optional):
    Relative tempo: 1.0 is normal, 2.0 twice as fast. Mapped to
    upstream speed = rate. Leave unset to keep the default.

- screen_color (string; optional):
    Colour of the LEDs on the screen. Unset keeps a cool white.

- seed (number; optional):
    0 to 1. Offsets the blinks and glances so a row of heads does not
    move in unison.

- shape (a value equal to: 'rectangle', 'square', 'circle', 'hexagon'; optional):
    The head's outline: \"rectangle\", \"square\", \"circle\" or
    \"hexagon\". Defaults to \"rectangle\".

- size (number; optional):
    The box the robot rests in, in CSS pixels. Hops, the antenna glow
    and the floor shadow draw past it. Default 160.

- speed (number; optional):
    Upstream tempo multiplier on every animation. 1 = normal. Prefer
    `rate` for the common contract; an explicit `speed` wins over
    `rate`.

- state (a value equal to: 'idle', 'thinking', 'searching', 'listening', 'speaking', 'working', 'happy', 'error', 'sleeping'; optional):
    What the robot is doing: \"idle\", \"thinking\", \"searching\",
    \"listening\", \"speaking\", \"working\", \"happy\", \"error\" or
    \"sleeping\". Each has its own face, motion and antenna light;
    switching plays a short glitch and cross-fade. Defaults to
    \"idle\".

- trim_color (string; optional):
    Colour of the ears and the antenna collar. Unset keeps pale steel."""
    _children_props: typing.List[str] = []
    _base_nodes = ['children']
    _namespace = 'dash_loading_components'
    _type = 'RobotHeadsRobotHead'


    def __init__(
        self,
        id: typing.Optional[typing.Union[str, dict]] = None,
        className: typing.Optional[str] = None,
        style: typing.Optional[typing.Any] = None,
        shape: typing.Optional[Literal["rectangle", "square", "circle", "hexagon"]] = None,
        state: typing.Optional[Literal["idle", "thinking", "searching", "listening", "speaking", "working", "happy", "error", "sleeping"]] = None,
        size: typing.Optional[NumberType] = None,
        color: typing.Optional[str] = None,
        trim_color: typing.Optional[str] = None,
        screen_color: typing.Optional[str] = None,
        speed: typing.Optional[NumberType] = None,
        paused: typing.Optional[bool] = None,
        interactive: typing.Optional[bool] = None,
        antenna: typing.Optional[bool] = None,
        floor_shadow: typing.Optional[bool] = None,
        seed: typing.Optional[NumberType] = None,
        aria_label: typing.Optional[str] = None,
        rate: typing.Optional[NumberType] = None,
        playing: typing.Optional[bool] = None,
        **kwargs
    ):
        self._prop_names = ['id', 'antenna', 'aria_label', 'className', 'color', 'floor_shadow', 'interactive', 'paused', 'playing', 'rate', 'screen_color', 'seed', 'shape', 'size', 'speed', 'state', 'style', 'trim_color']
        self._valid_wildcard_attributes =            []
        self.available_properties = ['id', 'antenna', 'aria_label', 'className', 'color', 'floor_shadow', 'interactive', 'paused', 'playing', 'rate', 'screen_color', 'seed', 'shape', 'size', 'speed', 'state', 'style', 'trim_color']
        self.available_wildcard_properties =            []
        _explicit_args = kwargs.pop('_explicit_args')
        _locals = locals()
        _locals.update(kwargs)  # For wildcard attrs and excess named props
        args = {k: _locals[k] for k in _explicit_args}

        super(RobotHeadsRobotHead, self).__init__(**args)

setattr(RobotHeadsRobotHead, "__init__", _explicitize_args(RobotHeadsRobotHead.__init__))
