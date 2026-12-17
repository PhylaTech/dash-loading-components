"""Namespace for dlc.withicons -- illustrated SVG loaders from @withicons/loaders.

``Loader`` draws one of 50 small pictures in motion (``coffee``, ``rocket``,
``newton-cradle``, ``diya``...) as an inline SVG animated with CSS. ``Morph``
turns a list of icons into one another in a loop. Upstream has 34 art styles;
this build ships ``line`` (default), ``duo``, ``sketch`` and ``pixel``.

Several names repeat other families (``spinner``, ``ripple``, ``orbit``,
``dots-wave``); the drawings differ, so qualify them as ``dlc.withicons``.

Usage::

    import dash_loading_components as dlc

    dlc.withicons.Loader(name="coffee", variant="duo", size=64, color="#f97316")
    dlc.withicons.Morph(items=["loader:spinner", "check-circle"], effect="zoom")
"""

from ..WithiconsLoader import WithiconsLoader as Loader
from ..WithiconsMorph import WithiconsMorph as Morph

LOADERS = [
    # common
    "bars-equalizer", "chat-typing", "clock", "dots-bounce", "dots-typing",
    "dots-wave", "download", "grid-pulse", "hourglass", "orbit",
    "progress-bar", "refresh", "ring-dual", "ripple", "search-scan",
    "spinner", "spinner-dots", "spinner-spokes", "square-flip", "upload",
    # creative
    "ai-sparkle", "atom", "battery-charge", "blocks-stack", "book",
    "bubbles", "coffee", "day-night", "dna", "fireflies",
    "gears", "icon-morph", "infinity", "ink-drop", "newton-cradle",
    "paper-plane", "plant-grow", "radar", "rocket", "shape-shift",
    # festival
    "christmas-tree", "confetti", "crescent", "diya", "fireworks",
    "ghost", "gift", "hearts", "lantern", "snowfall",
]

VARIANTS = ["line", "duo", "sketch", "pixel"]

__all__ = ["Loader", "Morph", "LOADERS", "VARIANTS"]
