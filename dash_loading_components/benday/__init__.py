"""Namespace for dlc.benday -- any image halftoned into animated dots.

``Logo`` bakes an image ``src`` (a URL or data URI) into a dot map in the
browser and draws it on a 2D canvas as a thinking indicator. ``state`` is
``thinking`` (the ``preset`` animation runs), ``idle`` or ``done`` (the dots
settle back into the crisp mark). It pauses off screen, follows
``prefers-reduced-motion`` and takes ``currentColor`` unless ``color`` is set.

Usage::

    import dash_loading_components as dlc

    dlc.benday.Logo(src="/assets/logo.svg", preset="orbit", size=96)
    dlc.benday.Logo(src=dlc.benday.DEMO_SRC, state="done")

benday is MIT, by Kacem Mathlouthi. It ships as source, not an npm package, so
it is vendored under src/lib/components/benday/vendor/.
"""

from urllib.parse import quote

from ..BendayLogo import BendayLogo as Logo

# Name to what it does (benday's own descriptions), in its gallery order.
PRESETS = {
    "contour": "A wave follows the mark’s thickness from outline to core.",
    "shimmer": "A lit band sweeps across the mark on the diagonal.",
    "ripple": "Concentric rings pulse outward from the center.",
    "breathe": "The whole mark swells and settles with a soft edge delay.",
    "scan": "A narrow vertical beam traverses the silhouette.",
    "cascade": "One signal follows the lattice in serpentine order.",
    "weave": "Counter-moving diagonal bands cross through the mark.",
    "rain": "Offset droplets descend each column with soft tails.",
    "swirl": "The mark twists around its center, with outer dots lagging.",
    "orbit": "A soft energy point circles the center of the mark.",
    "comet": "A bright head and tapered tail chase around the mark.",
    "radar": "A rotating search beam crosses the logo with a soft wake.",
    "pinwheel": "Three curved blades rotate around a steady core.",
    "beacon": "Emphasis hands off between the four cardinal directions.",
    "flicker": "A stable random subset of dots blinks at any moment.",
    "wave": "A soft traveling current bends the dot lattice.",
    "equalizer": "Independent column levels rise and fall like a spectrum.",
    "resolve": "Dots assemble in stable random order, then dissolve.",
    "scatter": "Dots drift off the lattice, then reconverge into the mark.",
    "magnetic": "The field pulls toward its center and releases.",
    "glitch": "Brief horizontal faults disturb a few rows, then clear.",
}

# A small mark to try the family on without hosting an image: a ring around a
# triangle. A data URI, so it needs no CORS and no assets folder.
_DEMO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100">'
    '<circle cx="50" cy="50" r="40" fill="none" stroke="#000" stroke-width="12"/>'
    '<path d="M38 33 L70 50 L38 67 Z" fill="#000"/></svg>'
)
DEMO_SRC = "data:image/svg+xml," + quote(_DEMO_SVG)

__all__ = ["Logo", "PRESETS", "DEMO_SRC"]
