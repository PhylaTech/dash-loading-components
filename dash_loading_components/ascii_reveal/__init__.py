"""Namespace for dlc.ascii_reveal -- a loading wrapper and skeleton from ascii-reveal.

Not a spinner: ``Reveal`` wraps part of a layout, and while it loads the text,
images, canvases and videos inside scramble into ASCII glyphs, then decode back
into place. Left alone it follows Dash, loading while a callback is updating
anything inside it, so it goes where ``dcc.Loading`` would. ``Skeleton`` is a
placeholder drawn in the same glyphs, for content that has not arrived yet.

Neither is in ``dlc.list_libraries()``: that lists the spinner families, which
share ``size``, ``color``, ``rate`` and ``playing``.

Usage::

    import dash_loading_components as dlc
    from dash import html

    dlc.ascii_reveal.Reveal(
        html.Div(dlc.ascii_reveal.Skeleton(lines=3), id="report"),
        preset="decode",
    )

A callback writing to ``report`` scrambles it while it runs and decodes the
result. Mark children with ``data-ascii`` to tune how they take part::

    html.Div(..., **{"data-ascii": "surface"})  # cards: frame first, then fade in
    html.Button(..., **{"data-ascii": "fade"})  # buttons, chips: fade on the wave
    html.Div(..., **{"data-ascii": "skip"})  # left alone, stays usable
"""

from ..AsciiRevealReveal import AsciiRevealReveal as Reveal
from ..AsciiRevealSkeleton import AsciiRevealSkeleton as Skeleton

PRESETS = ["decode", "dither", "terminal", "blueprint"]
MASCOTS = ["spider", "ghost", "pumpkin", "bat"]
SKELETON_VARIANTS = ["dither", "scan", "braille", "terminal"]

__all__ = ["Reveal", "Skeleton", "PRESETS", "MASCOTS", "SKELETON_VARIANTS"]
