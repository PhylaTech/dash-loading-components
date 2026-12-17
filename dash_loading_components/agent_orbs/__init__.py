"""Namespace for dlc.agent_orbs -- tintable SVG agent-status orbs from @yogesharc/thinking-orbs.

``Orb`` renders one of nine states an AI agent can be in (``idle``, ``working``,
``reasoning``, ``searching``, ``background``, ``using``, ``retrying``,
``compacting``, ``waiting``) as a ring of dots in SVG. It draws in the page's
text color at any pixel size; ``color`` tints it. ``variant`` picks a look of
the state, ``shape`` and ``render`` change the form of the dots.

This is not :mod:`dash_loading_components.thinking_orbs`, which wraps the
unrelated ``thinking-orbs`` package.

Usage::

    import dash_loading_components as dlc

    dlc.agent_orbs.Orb(state="reasoning", size=32)
    dlc.agent_orbs.Orb(state="using", variant="scroll", direction="down", color="#f97316")
    dlc.agent_orbs.Orb(state="working", shape="cube", render="halftone")
"""

from ..AgentOrbsOrb import AgentOrbsOrb as Orb

ORB_STATES = [
    "idle", "working", "reasoning", "searching", "background",
    "using", "retrying", "compacting", "waiting",
]

# Each state's own looks, "default" first (upstream's VARIANTS).
ORB_VARIANTS = {
    "idle": ["default", "blink"],
    "working": ["default", "gyro"],
    "reasoning": ["default", "twins"],
    "searching": ["default", "lighthouse"],
    "background": ["default", "spiral"],
    "using": ["default", "tap", "scroll", "type", "zoom", "snap", "record"],
    "retrying": ["default", "surge"],
    "compacting": ["default", "squeeze", "fuse"],
    "waiting": ["default"],
}

ORB_SHAPES = ["sphere", "cube", "octahedron", "tetrahedron", "torus"]
ORB_RENDERS = [
    "circles", "dashes", "squares", "crosses", "mesh", "halftone", "lines", "verticalLines",
]

__all__ = ["Orb", "ORB_STATES", "ORB_VARIANTS", "ORB_SHAPES", "ORB_RENDERS"]
