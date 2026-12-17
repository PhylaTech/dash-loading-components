"""Namespace for dlc.ai_spinner -- 72 canvas style sets from @x-mesh/ai-spinner.

``Spinner`` draws one style ``set`` (``"galaxy"``, ``"pulse"``, ...) animating
one of nine ``state`` values an AI can be in: ``working``, ``searching``,
``solving``, ``listening``, ``connecting``, ``weaving``, ``composing``,
``breathing`` and ``shaping``. ``color`` takes any CSS color and ``size`` any
pixel size (below 32 each set switches to a coarser compact design).

Usage::

    import dash_loading_components as dlc

    dlc.ai_spinner.Spinner(set="galaxy", state="searching", size=32, color="#417add")
"""

from ..AiSpinnerSpinner import AiSpinnerSpinner as Spinner

SET_NAMES = [
    "aura", "aurora", "bars", "blob", "bloom", "bokeh", "bounce", "burst", "cards",
    "cells", "chain", "cloth", "coil", "comet", "confetti", "dash", "dial", "domino",
    "drip", "dust", "eyes", "facet", "ferro", "field", "fizz", "flame", "flock",
    "fold", "galaxy", "glitch", "globe", "glyph", "goo", "gyro", "halftone", "halo",
    "harp", "helix", "hive", "iso", "jelly", "kaleido", "knot", "marble", "matrix",
    "mochi", "moire", "pendulum", "plexus", "pond", "pulse", "quad", "radar", "rev",
    "ribbon", "ricochet", "ridge", "sand", "shatter", "smoke", "spark", "spiro",
    "sprout", "stamp", "strokes", "swirl", "tide", "truchet", "tunnel", "twister",
    "wire", "worm",
]

STATES = [
    "working", "searching", "solving", "listening", "connecting",
    "weaving", "composing", "breathing", "shaping",
]

__all__ = ["Spinner", "SET_NAMES", "STATES"]
