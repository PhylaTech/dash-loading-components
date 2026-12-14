"""Namespace for dlc.ai_spinner -- 72 canvas styles from @x-mesh/ai-spinner.

``Spinner`` renders one of 72 style sets, each with the same nine AI-activity
states: ``working``, ``searching``, ``solving``, ``listening``, ``connecting``,
``weaving``, ``composing``, ``breathing`` and ``shaping``. The style is a prop
(``set``), so there is no ``dlc.ai_spinner.galaxy``. Callbacks can drive
``set`` and ``state`` live.

Usage::

    import dash_loading_components as dlc

    dlc.ai_spinner.Spinner(set="galaxy", state="searching", size=48)
    dlc.ai_spinner.Spinner(set="knot", state="composing", color="#417add", rate=1.5)
"""

from ..AiSpinnerSpinner import AiSpinnerSpinner as Spinner

# Upstream SPINNER_SETS order in @x-mesh/ai-spinner 0.3.0.
SPINNER_SETS = [
    "matrix", "bars", "dial", "strokes", "blob", "quad", "glyph", "hive",
    "halo", "bounce", "facet", "eyes", "sprout", "tide", "goo", "pond",
    "cards", "mochi", "ribbon", "bloom", "dust", "flock", "moire", "tunnel",
    "pendulum", "spiro", "worm", "glitch", "domino", "ridge", "halftone",
    "coil", "kaleido", "wire", "ferro", "harp", "comet", "galaxy", "knot",
    "swirl", "cells", "drip", "burst", "truchet", "iso", "gyro", "spark",
    "jelly", "fizz", "cloth", "globe", "fold", "sand", "bokeh", "smoke",
    "field", "chain", "flame", "aurora", "twister", "radar", "pulse",
    "plexus", "marble", "helix", "aura", "shatter", "confetti", "dash",
    "ricochet", "stamp", "rev",
]

SPINNER_STATES = [
    "working", "searching", "solving", "listening", "connecting",
    "weaving", "composing", "breathing", "shaping",
]

# A diverse slice of the 72 for the gallery index. Every set still has a
# detail route and appears in list_spinners.
OVERVIEW_SETS = [
    "matrix", "bars", "galaxy", "knot", "flame", "jelly",
    "helix", "radar", "aurora", "globe", "confetti", "plexus",
    "pulse", "swirl", "hive", "marble", "halo", "comet",
]

__all__ = ["Spinner", "SPINNER_SETS", "SPINNER_STATES", "OVERVIEW_SETS"]
