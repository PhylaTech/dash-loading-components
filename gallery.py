"""Gallery for dash-loading-components.

  /                      overview: every family, one card per spinner
  /c/<family>/<Name>     component page: live demo, controls, snippets, props
  /c/ascii_reveal/Reveal the loading wrapper: live demo against a slow callback
  /credits               upstream packages and their licenses

Run locally with `pixi run gallery`. Deployed behind gunicorn as
`gallery:server` (see the Dockerfile).
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
import logging
import os
import re
import time
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import unquote

os.environ.setdefault("REACT_VERSION", "19.2.4")

import dash
import dash_mantine_components as dmc
from dash_iconify import DashIconify
from flask import Response, request
from dash import (
    ALL, MATCH, ClientsideFunction, Dash, Input, Output, State, callback, clientside_callback, ctx, dcc, html, no_update,
)

import dash_loading_components as dlc
from dash_loading_components.registry import COMPONENT_LOOKUP, FAMILIES, FAMILY_LOOKUP

try:
    import black
except ImportError:  # pragma: no cover - deployment installs Black in the venv
    black = None

logger = logging.getLogger(__name__)

try:
    dash._dash_renderer._set_react_version("19.2.4")
except Exception as exc:  # pragma: no cover
    print("warn: could not set React version via _set_react_version:", exc)

REPO_URL = "https://github.com/PhylaTech/dash-loading-components"
ISSUE_REQUEST_URL = f"{REPO_URL}/issues/new?template=library-request.yml"
SITE_URL = "https://dash-loading-components.phylatech.com"

DEFAULT_COLOR = "#f97316"
DEFAULT_SIZE = 48

# Size presets for the workbench (px), loading.dev-style Small / Medium / Large
SIZE_PRESETS = [("Small", 24), ("Medium", 48), ("Large", 96)]
SIZE_PRESET_VALUES = {v for _, v in SIZE_PRESETS}
SIZE_PRESET_DEFAULT = 48
SIZE_MIN, SIZE_MAX = 4, 512  # px bounds of the custom size field

# Workbench control order (props not listed follow in family order)
WORKBENCH_PROP_PRIORITY = [
    "state", "size", "height", "width", "color", "on_opacity", "off_color", "off_opacity", "rate", "playing",
    "grid_size", "gap", "effect", "shape", "glow", "min_opacity",
    "density", "particle_radius", "theme", "hue", "force_motion", "dots",
    "easing", "cap", "sweep", "direction", "origin",
    "thickness", "stroke", "stroke_width", "stroke_width_secondary",
    "stroke_length", "bg_opacity", "secondary_color", "margin",
    "play_state", "paused", "loading", "enabled", "visible", "still",
    "reverse", "dense", "variant", "rotate", "mirror", "contained",
    "container_color", "size_ratio", "radius", "bar_count", "dot_count",
    "dot_size", "ring_count", "ring_gap", "alternate", "orbit_radius", "stagger",
    "text", "text_color", "aria_label", "className",
]

PROP_SECTION_TITLES = {
    "size": "Size",
    "height": "Height",
    "width": "Width",
    "color": "Color",
    "rate": "Rate",
    "playing": "Playing",
    "easing": "Easing",
    "cap": "Cap",
    "play_state": "State",
    "state": "State",
    "thickness": "Thickness",
    "stroke": "Stroke",
    "stroke_width": "Stroke width",
    "secondary_color": "Secondary color",
    "margin": "Margin",
    "loading": "Loading",
    "enabled": "Enabled",
    "visible": "Visible",
    "paused": "Paused",
    "variant": "Variant",
    "contained": "Contained",
    "container_color": "Container color",
    "size_ratio": "Size ratio",
    "radius": "Radius",
    "text": "Text",
    "text_color": "Text color",
    "aria_label": "aria-label",
    "className": "Custom classes",
    "sweep": "Sweep",
    "direction": "Direction",
    "origin": "Origin",
    "animation_duration": "Animation duration",
    "still": "Still",
    "reverse": "Reverse",
    "ring_count": "Ring count",
    "ring_gap": "Ring gap",
    "alternate": "Alternate",
    "orbit_radius": "Orbit radius",
    "stagger": "Stagger",
    "dense": "Dense",
    "bg_opacity": "Track opacity",
    "stroke_length": "Stroke length",
    "stroke_width_secondary": "Secondary stroke",
    "bar_count": "Bar count",
    "dot_count": "Dot count",
    "dot_size": "Dot size",
    "off_color": "Off color",
    "off_opacity": "Off opacity",
    "on_opacity": "On opacity",
    "rotate": "Rotate",
    "mirror": "Mirror",
    "grid_size": "Grid size",
    "gap": "Gap",
    "effect": "Effect",
    "shape": "Shape",
    "color_mode": "Color mode",
    "glow": "Glow",
    "inactive": "Inactive cells",
    "inactive_opacity": "Inactive opacity",
    "min_opacity": "Dim opacity",
    "density": "Density",
    "particle_radius": "Particle radius",
    "theme": "Theme",
    "hue": "Hue",
    "force_motion": "Force motion",
    "trim_color": "Trim color",
    "screen_color": "Screen color",
    "interactive": "Interactive",
    "antenna": "Antenna",
    "floor_shadow": "Floor shadow",
    "seed": "Seed",
    "dots": "Dots",
    "render": "Render",
    "tilt": "Tilt",
    "label": "Label",
}

PROP_SECTION_COPY = {
    "size": "The spinner’s dimensions in pixels. The presets are Small (24), Medium (48) and Large (96). Every dlc component takes it.",
    "height": "Height in pixels, for loaders that size their height separately from their width.",
    "width": "Width in pixels, for loaders that size their width separately from their height.",
    "color": "Any valid CSS color. Every dlc component takes it.",
    "rate": (
        "Relative tempo: 1.0 is this spinner’s own tempo, the one it runs at "
        "upstream with no tempo prop set; 2.0 is twice as fast. Every dlc "
        "component takes it, whatever unit its library uses underneath."
    ),
    "playing": "False freezes the animation where it is. Every dlc component takes it.",
    "easing": "How the motion accelerates through each cycle.",
    "cap": "How the ends of the stroke are drawn: round finishes them with a half circle, flat cuts them square.",
    "play_state": "Pauses or resumes the animation.",
    "thickness": "Stroke thickness.",
    "stroke": "Stroke width in pixels.",
    "stroke_width": "Stroke width in pixels.",
    "secondary_color": "Color of the track, or of the second tone on loaders that use two. Empty keeps the spinner’s own.",
    "margin": "Spacing between the spinner’s elements, in pixels.",
    "loading": "Whether the spinner renders.",
    "enabled": "Whether the spinner renders.",
    "visible": "Whether the spinner renders.",
    "variant": "Visual variant.",
    "contained": "Draws the Material container behind the indicator.",
    "container_color": "Color of the Material container. Empty keeps the spinner’s own.",
    "size_ratio": "Size of the indicator relative to its container.",
    "radius": "Corner or arc radius.",
    "text": "Optional label rendered with the indicator.",
    "text_color": "Color of the label. Empty keeps the spinner’s own.",
    "aria_label": "Accessible name announced to assistive technology.",
    "className": (
        "Extra classes for tweaking the spinner in ways the library does not "
        "provide. On loading_dev wrappers they land on the spinner root, as in "
        "loading.dev."
    ),
    "sweep": (
        "Which way the sweep runs: diagonal from the top left corner to the "
        "bottom right, rows from top to bottom, columns from left to right."
    ),
    "direction": "Which way the motion travels: out spreads from the center, in draws into it.",
    "origin": "Where the spinner grows from: center scales from the middle, bottom rises from the baseline.",
    "animation_duration": "Length of one loop in seconds.",
    "reverse": "Runs the animation backwards.",
    "dense": "A bolder, more compact OrbitProgress.",
    "bg_opacity": "Opacity of the track behind the stroke, from 0 to 1.",
    "stroke_length": "Fraction of the path that is stroked, from 0 to 1.",
    "stroke_width_secondary": "Stroke width of the background circle.",
    "bar_count": "Number of bars.",
    "dot_count": "Number of dots.",
    "dot_size": "Diameter of each dot in pixels.",
    "ring_count": "Number of concentric rings. Rings that would not fit inside the size are dropped.",
    "ring_gap": "Gap between rings in pixels.",
    "alternate": "Turns every other ring the opposite way.",
    "orbit_radius": "Radius of the orbit relative to the size.",
    "stagger": "Offsets each dot’s pulse from the last.",
    "off_color": "Color of the unlit dots, drawn at the off opacity. Empty uses the on color.",
    "off_opacity": "Opacity of the unlit dots, from 0 to 1. At 0 only the lit dots show; at 1 the off color is solid.",
    "on_opacity": "Opacity of the lit dots, from 0 to 1.",
    "rotate": "Turns the animation clockwise: 90° makes a loop that grows upward grow to the right.",
    "mirror": "Mirrors the animation left to right, before any rotation.",
    "grid_size": "Cells per side. The dots are sized to fill the size given, so a bigger grid means smaller dots.",
    "gap": "Space between cells in pixels, taken out of the size before the dots are sized.",
    "effect": "What a cell does when its turn comes: pulse fades and scales it, spin turns it, drop lets it fall in.",
    "shape": "The shape each cell is drawn as.",
    "color_mode": "How the color is spread over the grid: solid paints every cell the same, the rest ramp it across or around the grid.",
    "glow": "Blur radius of the halo behind each lit cell, in pixels. 0 draws none.",
    "inactive": "How cells outside the pattern are drawn: dimmed, hidden altogether, or solid in the inactive color.",
    "inactive_opacity": "Opacity of the dimmed cells, from 0 to 1. Only applies while inactive cells are dimmed.",
    "min_opacity": "Opacity a lit cell falls to between its turns, from 0 to 1.",
    "density": "Geometry detail multiplier. Upstream clamps it to 0.35-2. 1 is the native look.",
    "particle_radius": "Particle thickness multiplier. Upstream clamps it to 0.5-2.5. 1 is the native look.",
    "theme": "Canvas colour scheme. auto follows the browser prefers-color-scheme; dark and light pin it.",
    "hue": "A single hue from 0 to 360 that recolours every particle. -1 keeps the loader's native palette. color overrides hue when both are set.",
    "force_motion": "Keep animating even when the operating system asks for reduced motion.",
    "dots": "Dot-count multiplier. 1 is the tuned look.",
}

# Upstream tempo and pause props, replaced on the page by the contract's
# `rate` and `playing` (src/lib/contract.js translates them back).
NATIVE_TEMPO_PROPS = frozenset({"duration", "speed", "speed_multiplier", "speed_plus", "animation_duration"})
NATIVE_PLAY_PROPS = frozenset({"play_state", "paused", "still"})
# react-loader-spinner has no tempo prop at all, so rate does nothing there.
RATELESS_FAMILIES = frozenset({"loader_spinner"})

# loading.dev short blurbs (from loading.dev spinner pages)
LOADING_DEV_BLURBS = {
    "Arc": "A single open stroke rotating in a circle.",
    "Atom": "Three rings tumbling inside a circle.",
    "Orbit": "A fading half-arc rotating around a dot.",
    "Wave": "Five bars rising and falling in a wave.",
    "Ring": "An arc rotating in a faint circle.",
    "Pulse": "A ring rippling outward from a dot.",
    "Cascade": "Three nested arcs fanning into a spiral and snapping back in line.",
    "Comet": "A full ring fading into its tail.",
    "Morph": "A square rounding into a circle and back as it turns.",
    "Loading": "The loading.dev mark, its brightest block circling the ring.",
    "Blocks": "Nine blocks shrinking and growing in a sweep across a grid.",
    "Clock": "A clock hand sweeping around a faint face.",
    "Dual": "Two arcs turning in opposite directions.",
    "Eclipse": "Two dots trading places, one passing behind the other.",
    "Ripple": "Three rings spreading out from the center.",
    "Snake": "An arc stretching and shrinking as it circles.",
    "Swirl": "A bright cell chasing its trail around a square.",
    "Trace": "A dash tracing the outline of a rounded square.",
    "Flip": "A square flipping over on one axis, then the other.",
    "Gather": "Four blocks pulling together, turning, and pushing apart.",
    "Leap": "Three dots in a row, the last one leaping to the front.",
    "Slide": "Three dots sliding into the empty corner of a square.",
    "Classic": "Twelve fading bars arranged in a radial pattern.",
    "ClassicV2": "Two lit ticks stepping around a ring of eight.",
    "BouncingDots": "Three staggered dots bouncing up and down.",
    "CircularDots": "Eight dots in a ring, the brightest hopping around.",
    "LinearDots": "Three dots lighting up in turn from left to right.",
}

# From loading-dev d.ts: which wrappers expose easing / cap
LOADING_DEV_EASING = {
    "Arc", "Atom", "Clock", "Comet", "Dual", "Orbit", "Radar", "Ring", "Snake", "Trace"
}
LOADING_DEV_CAP = {"Arc", "Cascade", "Dual", "Ring", "Snake", "Trace"}

# grids is the frame data a flicker preset fills in, not a knob.
SKIP_UI_PROPS = {"id", "style", "setProps", "grids"}

# Control definitions. `default` is what the control starts at; per-spinner
# corrections live in UPSTREAM_DEFAULTS. A color default of "" means "leave
# it to the spinner": the field starts empty and nothing is sent.
PROP_SPECS: dict[str, dict[str, Any]] = {
    "size": {"kind": "slider", "min": 12, "max": 120, "step": 1, "default": DEFAULT_SIZE},
    "color": {"kind": "color", "default": DEFAULT_COLOR},
    "playing": {"kind": "bool", "default": True},
    "easing": {"kind": "enum", "options": ["linear", "ease-in-out", "stacked"],
               "labels": {"linear": "Linear", "ease-in-out": "Eased", "stacked": "Stacked"},
               "default": "linear"},
    "cap": {"kind": "enum", "options": ["round", "flat"],
            "labels": {"round": "Round", "flat": "Flat"}, "default": "round"},
    "stroke": {"kind": "slider", "min": 1, "max": 12, "step": 1, "default": 4},
    "className": {"kind": "text", "default": "", "placeholder": "e.g. opacity-40"},
    "sweep": {"kind": "enum", "options": ["diagonal", "rows", "columns"],
              "labels": {"diagonal": "Diagonal", "rows": "Rows", "columns": "Columns"},
              "default": "diagonal"},
    "direction": {"kind": "enum", "options": ["out", "in"],
                  "labels": {"out": "Out", "in": "In"}, "default": "out"},
    "origin": {"kind": "enum", "options": ["center", "bottom"],
               "labels": {"center": "Center", "bottom": "Bottom"}, "default": "center"},
    "margin": {"kind": "slider", "min": 0, "max": 16, "step": 1, "default": 2},
    "loading": {"kind": "bool", "default": True},
    "height": {"kind": "slider", "min": 2, "max": 120, "step": 1, "default": DEFAULT_SIZE},
    "width": {"kind": "slider", "min": 2, "max": 160, "step": 1, "default": DEFAULT_SIZE},
    "thickness": {"kind": "slider", "min": 20, "max": 200, "step": 5, "default": 100},
    "secondary_color": {"kind": "color", "default": ""},
    "enabled": {"kind": "bool", "default": True},
    "stroke_width": {"kind": "slider", "min": 1, "max": 12, "step": 1, "default": 4},
    "radius": {"kind": "slider", "min": 0, "max": 20, "step": 0.5, "default": 0},
    "visible": {"kind": "bool", "default": True},
    "aria_label": {"kind": "text", "default": "", "placeholder": "loading"},
    "text": {"kind": "text", "default": "", "placeholder": "Loading…"},
    "text_color": {"kind": "color", "default": ""},
    "variant": {"kind": "dropdown", "options": ["default", "dotted", "disc", "spoke", "bars"],
                "default": "default"},
    "paused": {"kind": "bool", "default": False},
    "contained": {"kind": "bool", "default": False},
    "container_color": {"kind": "color", "default": ""},
    "size_ratio": {"kind": "slider", "min": 0.2, "max": 1.0, "step": 0.05, "default": 1.0},
    "animation_duration": {"kind": "slider", "min": 0.2, "max": 3.0, "step": 0.1, "default": 1.0},
    "still": {"kind": "bool", "default": False},
    "reverse": {"kind": "bool", "default": False},
    "dense": {"kind": "bool", "default": False},
    "bg_opacity": {"kind": "slider", "min": 0.0, "max": 1.0, "step": 0.05, "default": 0.1},
    "stroke_length": {"kind": "slider", "min": 0.05, "max": 1.0, "step": 0.05, "default": 0.15},
    "stroke_width_secondary": {"kind": "slider", "min": 1, "max": 12, "step": 1, "default": 2},
    "bar_count": {"kind": "slider", "min": 2, "max": 12, "step": 1, "default": 5},
    "dot_count": {"kind": "slider", "min": 2, "max": 12, "step": 1, "default": 3},
    "dot_size": {"kind": "slider", "min": 2, "max": 24, "step": 1, "default": 8},
    "ring_count": {"kind": "slider", "min": 1, "max": 8, "step": 1, "default": 3},
    "ring_gap": {"kind": "slider", "min": 0, "max": 24, "step": 1, "default": 6},
    "alternate": {"kind": "bool", "default": True},
    "orbit_radius": {"kind": "slider", "min": 0.2, "max": 1.0, "step": 0.05, "default": 0.5},
    "stagger": {"kind": "bool", "default": True},
    "off_color": {"kind": "color", "default": ""},
    "off_opacity": {"kind": "slider", "min": 0.0, "max": 1.0, "step": 0.02, "default": 0.16},
    "on_opacity": {"kind": "slider", "min": 0.0, "max": 1.0, "step": 0.02, "default": 1.0},
    "rotate": {"kind": "enum", "options": [0, 90, 180, 270],
               "labels": {0: "0°", 90: "90°", 180: "180°", 270: "270°"}, "default": 0},
    "mirror": {"kind": "bool", "default": False},
}

RATE_SPEC: dict[str, Any] = {"kind": "slider", "min": 0.5, "max": 3.0, "step": 0.1, "default": 1.0}

# react-loading-indicators gives each spinner its own curve, several of them
# cubic-beziers, so the control starts empty ("Default") rather than naming
# one that would be wrong for most of the family.
INDICATORS_EASING_SPEC: dict[str, Any] = {
    "kind": "dropdown",
    "options": ["linear", "ease-in", "ease-out", "ease-in-out"],
    "default": None,
}

INDICATORS_VARIANT = {
    "OrbitProgress": {
        "kind": "dropdown",
        "options": ["disc", "dotted", "spokes", "split-disc", "track-disc"],
        "default": "disc",
    },
    "ThreeDot": {
        "kind": "dropdown",
        "options": ["pulsate", "bob", "brick-stack", "bounce"],
        "default": "pulsate",
    },
}

PREMIUM_THICKNESS_SPEC = {"kind": "slider", "min": 1, "max": 12, "step": 1, "default": 2}

FLICKER_VARIANT_SPEC = {"kind": "enum", "options": ["5x5", "7x7", "9x9"],
                        "labels": {"5x5": "5×5", "7x7": "7×7", "9x9": "9×9"}, "default": "7x7"}

# gridora's grid props, with upstream's own defaults (GRID_LOADER_DEFAULTS).
# Several names collide with a family-wide spec that means something else
# there: gridora's `easing` is a CSS curve, not loading.dev's three presets,
# and its `direction` is animation-direction, not "out of / into the centre".
GRIDORA_SPECS: dict[str, dict[str, Any]] = {
    "grid_size": {"kind": "slider", "min": 2, "max": 12, "step": 1, "default": 3},
    "gap": {"kind": "slider", "min": 0, "max": 8, "step": 0.5, "default": 2.5},
    "glow": {"kind": "slider", "min": 0, "max": 16, "step": 1, "default": 0},
    "inactive_opacity": {"kind": "slider", "min": 0.0, "max": 1.0, "step": 0.02, "default": 0.08},
    "min_opacity": {"kind": "slider", "min": 0.0, "max": 1.0, "step": 0.05, "default": 0.2},
    "effect": {"kind": "dropdown", "options": [
        "pulse", "fade", "scale", "blink", "bounce", "swing", "flip", "jelly", "glow", "spin",
        "wobble", "swell", "drop", "rise", "zoom", "pop", "flicker", "ping", "twist", "morph",
    ], "default": "pulse"},
    "shape": {"kind": "dropdown", "options": [
        "circle", "square", "rounded", "squircle", "diamond", "triangle",
        "hexagon", "star", "plus", "ring", "blob", "bar",
    ], "default": "circle"},
    "color_mode": {"kind": "dropdown", "options": [
        "solid", "horizontal", "vertical", "diagonal", "radial", "angular", "random", "cycle",
    ], "default": "solid"},
    "easing": {"kind": "dropdown", "options": [
        "ease", "linear", "ease-in", "ease-out", "ease-in-out",
        "cubic-bezier(0.34, 1.56, 0.64, 1)", "cubic-bezier(0.16, 1, 0.3, 1)", "steps(3, end)",
    ], "default": "ease"},
    "inactive": {"kind": "enum", "options": ["dim", "hidden", "solid"],
                 "labels": {"dim": "Dim", "hidden": "Hidden", "solid": "Solid"},
                 "default": "dim"},
    "direction": {"kind": "enum", "options": ["normal", "reverse", "alternate"],
                  "labels": {"normal": "Normal", "reverse": "Reverse", "alternate": "Alternate"},
                  "default": "normal"},
}

# loadersz canvas knobs. hue -1 and an empty color keep the native palette.
LOADERSZ_SPECS: dict[str, dict[str, Any]] = {
    "density": {"kind": "slider", "min": 0.35, "max": 2.0, "step": 0.05, "default": 1.0},
    "particle_radius": {"kind": "slider", "min": 0.5, "max": 2.5, "step": 0.05, "default": 1.0},
    "theme": {"kind": "enum", "options": ["auto", "dark", "light"],
              "labels": {"auto": "Auto", "dark": "Dark", "light": "Light"},
              "default": "auto"},
    "hue": {"kind": "slider", "min": -1, "max": 360, "step": 1, "default": -1},
    "color": {"kind": "color", "default": ""},
    "force_motion": {"kind": "bool", "default": False},
    "rate": {"kind": "slider", "min": 0.35, "max": 3.0, "step": 0.05, "default": 1.0},
}


# thinking-orbs knobs. Its ink is stock grey until `color` tints it, and
# `dot_size` is a radius multiplier where premium's is a diameter in px.
THINKING_ORBS_SPECS: dict[str, dict[str, Any]] = {
    "theme": LOADERSZ_SPECS["theme"],
    "color": {"kind": "color", "default": ""},
    "dots": {"kind": "slider", "min": 0.25, "max": 2.0, "step": 0.05, "default": 1.0},
    "dot_size": {"kind": "slider", "min": 0.5, "max": 2.0, "step": 0.05, "default": 1.0},
    "rate": {"kind": "slider", "min": 0.35, "max": 3.0, "step": 0.05, "default": 1.0},
}


# ai-spinner knobs. The page is one style set; `state` is a control. Its ink is
# the page's CSS color until `color` sets one, so color is sent only once set.
AI_SPINNER_SPECS: dict[str, dict[str, Any]] = {
    "state": {"kind": "dropdown", "options": dlc.ai_spinner.STATES, "default": "working"},
    "theme": LOADERSZ_SPECS["theme"],
    "color": {"kind": "color", "default": ""},
    "rate": {"kind": "slider", "min": 0.35, "max": 3.0, "step": 0.05, "default": 1.0},
}


# robot-heads knobs. The colour defaults are upstream's own, so they are sent only once changed;
ROBOT_HEADS_SPECS: dict[str, dict[str, Any]] = {
    "shape": {"kind": "enum", "options": ["rectangle", "square", "circle", "hexagon"],
              "labels": {"rectangle": "Rectangle", "square": "Square", "circle": "Circle",
                         "hexagon": "Hexagon"},
              "default": "rectangle"},
    "color": {"kind": "color", "default": "#2b49a3"},
    "trim_color": {"kind": "color", "default": "#93a6c8"},
    "screen_color": {"kind": "color", "default": "#e8f2ff"},
    "rate": {"kind": "slider", "min": 0.35, "max": 3.0, "step": 0.05, "default": 1.0},
    "interactive": {"kind": "bool", "default": True},
    "antenna": {"kind": "bool", "default": True},
    "floor_shadow": {"kind": "bool", "default": True},
    "seed": {"kind": "slider", "min": 0.0, "max": 1.0, "step": 0.01, "default": 0.0},
}


# @withicons/loaders knobs: the art styles this build ships, and an accessible
# name that upstream defaults to "Loading".
WITHICONS_SPECS: dict[str, dict[str, Any]] = {
    "variant": {"kind": "enum", "options": list(dlc.withicons.VARIANTS),
                "labels": {v: v.capitalize() for v in dlc.withicons.VARIANTS}, "default": "line"},
    "label": {"kind": "text", "default": "", "placeholder": "Loading"},
}


# agent-orbs knobs. The orb draws in currentColor, so `color` is the stock
# accent like every other family. shape and render are string enums here;
# only the combinations tested in tests/test_agent_orbs.py are offered.

# Pairings that paint but do not read: `using` draws a cursor and the torus
# ring hides most of it. Everything else is offered for every state.
AGENT_ORBS_UNSUITED: dict[str, dict[str, set[str]]] = {
    "using": {"shape": {"torus"}},
}

AGENT_ORBS_SPECS: dict[str, dict[str, Any]] = {
    "shape": {"kind": "dropdown", "options": dlc.agent_orbs.ORB_SHAPES, "default": "sphere"},
    "render": {"kind": "dropdown", "options": dlc.agent_orbs.ORB_RENDERS, "default": "circles"},
    "density": {"kind": "slider", "min": 0.25, "max": 2.0, "step": 0.05, "default": 1.0},
    "dot_size": {"kind": "slider", "min": 0.5, "max": 2.0, "step": 0.05, "default": 1.0},
    "tilt": {"kind": "slider", "min": 0, "max": 90, "step": 1, "default": 20},
    "direction": {"kind": "dropdown", "options": [
        "right", "up-right", "up", "up-left", "left", "down-left", "down", "down-right",
    ], "default": None},
    "label": {"kind": "text", "default": "", "placeholder": "e.g. Thinking"},
}


def agent_orbs_spec(prop: str, name: str | None) -> dict[str, Any] | None:
    """One state's version of an agent-orbs control (its own variants, suited shapes)."""
    if prop == "variant":
        return {"kind": "dropdown", "options": dlc.agent_orbs.ORB_VARIANTS[name], "default": "default"}
    spec = AGENT_ORBS_SPECS.get(prop)
    unsuited = AGENT_ORBS_UNSUITED.get(name, {}).get(prop)
    if spec and unsuited:
        return {**spec, "options": [o for o in spec["options"] if o not in unsuited]}
    return spec


def prop_spec(family: str, prop: str, name: str | None = None) -> dict[str, Any] | None:
    """Resolve control metadata for one prop of one spinner."""
    if family == "agent_orbs" and (prop == "variant" or prop in AGENT_ORBS_SPECS):
        return agent_orbs_spec(prop, name)
    if family == "ai_spinner" and prop in AI_SPINNER_SPECS:
        return AI_SPINNER_SPECS[prop]
    if family == "ai_spinner" and prop == "aria_label":
        return {"kind": "text", "default": "", "placeholder": "Assistant is working"}
    if family == "robot_heads" and prop in ROBOT_HEADS_SPECS:
        return ROBOT_HEADS_SPECS[prop]
    if family == "robot_heads" and prop == "aria_label":
        return {"kind": "text", "default": "", "placeholder": f"Robot, {name}"}
    if family == "withicons" and prop in WITHICONS_SPECS:
        return WITHICONS_SPECS[prop]
    if family == "thinking_orbs" and prop in THINKING_ORBS_SPECS:
        return THINKING_ORBS_SPECS[prop]
    if family == "thinking_orbs" and prop == "aria_label":
        # Upstream's per-state default is what an empty field leaves in place.
        label = "Thinking…" if name == "breathing" else f"{name.capitalize()}…"
        return {"kind": "text", "default": "", "placeholder": label}
    if family == "loadersz" and prop in LOADERSZ_SPECS:
        return LOADERSZ_SPECS[prop]
    if prop == "rate":
        return RATE_SPEC
    if prop == "easing" and family == "indicators":
        return INDICATORS_EASING_SPEC
    if prop == "variant" and family == "indicators" and name in INDICATORS_VARIANT:
        return INDICATORS_VARIANT[name]
    if prop == "thickness" and family == "premium":
        return PREMIUM_THICKNESS_SPEC
    if prop == "variant" and family == "flicker":
        return FLICKER_VARIANT_SPEC
    if family == "gridora" and prop in GRIDORA_SPECS:
        return GRIDORA_SPECS[prop]
    return PROP_SPECS.get(prop)


def _for(family: str, names: str, value: Any) -> dict[tuple[str, str], Any]:
    return {(family, name): value for name in names.split()}


# The wrappers share one prop list per family, but a spinner does not always
# use all of it: react-spinners' ClipLoader has no margin, most ldrs loaders
# draw no stroke. A control for a prop the spinner ignores would do nothing,
# so the gallery leaves it out. tests/test_gallery_controls.py checks that
# every control left in changes what renders.
IGNORED_PROPS: dict[tuple[str, str], frozenset[str]] = {
    **_for("ldrs", "Helix DotPulse Orbit Quantum Jelly Hourglass DotWave Mirage Ping",
           frozenset({"stroke"})),
    **_for("spinners", "ClipLoader HashLoader PropagateLoader MoonLoader RingLoader BounceLoader",
           frozenset({"margin", "height", "width"})),
    **_for("spinners", "BeatLoader SyncLoader PulseLoader GridLoader",
           frozenset({"height", "width"})),
    **_for("spinners", "ScaleLoader", frozenset({"size"})),
    **_for("spinners", "BarLoader", frozenset({"size", "margin"})),
    **_for("spinners_react", "SpinnerDotted SpinnerRound SpinnerRoundOutlined SpinnerRoundFilled",
           frozenset({"secondary_color"})),
    **_for("loader_spinner", "TailSpin", frozenset({"secondary_color"})),
    **_for("loader_spinner", "Oval", frozenset({"radius"})),
    **_for("loader_spinner", "Rings BallTriangle Grid",
           frozenset({"secondary_color", "stroke_width"})),
    **_for("loader_spinner", "ThreeDots Circles",
           frozenset({"secondary_color", "stroke_width", "radius"})),
    # Fixed palettes of their own, so color does nothing either.
    **_for("loader_spinner", "DNA Hourglass",
           frozenset({"color", "secondary_color", "stroke_width", "radius"})),
    **_for("loader_spinner", "InfinitySpin",
           frozenset({"height", "secondary_color", "stroke_width", "radius", "visible"})),
    **_for("premium", "SpinnerCircle SpinnerDots SpinnerBars PulseDots PulseWave InfinityLoader",
           frozenset({"secondary_color"})),
    **_for("premium", "OrbitDots", frozenset({"thickness"})),
    **_for("premium", "BouncingDots", frozenset({"size", "reverse"})),
    # Size already sets the box (2:1); explicit height/width would override it.
    **_for("premium", "ShimmerBox", frozenset({"height", "width"})),
    **_for("premium", "ButtonSpinner", frozenset({"secondary_color", "reverse"})),
    **_for("premium", "SuccessCheckmark", frozenset({"secondary_color"})),
    **_for("indicators", "Atom BlinkBlur Commet FourSquare LifeLine Mosaic Riple Slab TrophySpin",
           frozenset({"variant"})),
}

def _flicker_no_ops(name: str) -> frozenset[str]:
    """Orientation controls that would change nothing: a loop symmetric left
    to right ignores mirror, one symmetric under a quarter turn ignores rotate."""
    frames = dlc.flicker.PRESETS[name].frames
    mirrored = tuple(tuple(row[::-1] for row in f) for f in frames)
    turned = tuple(tuple("".join(f[6 - c][r] for c in range(7)) for r in range(7)) for f in frames)
    return frozenset({"mirror"} if mirrored == frames else set()) | ({"rotate"} if turned == frames else set())


IGNORED_PROPS.update({("flicker", name): _flicker_no_ops(name) for name in dlc.flicker.PRESETS})

# A gridora page *is* one motion variant, so `variant` is the page, not a
# control. The rest do nothing from a variant page: cell_size and dot_size are
# derived from `size`; colors, mask, sequence, spread and offset only bite once
# they replace the variant's own pattern (and color_mode ramps a `colors` list,
# so with one color every mode paints the same grid); inactive and
# inactive_opacity need a variant that leaves cells unlit, and `reverse` one
# whose phase order is not symmetric, neither of which holds for a third of the
# 133; max_opacity and the scale pair tune the far end of a cycle; label and
# respect_reduced_motion change no frame at all.
GRIDORA_NO_OPS = frozenset({
    "variant", "cell_size", "dot_size", "colors", "color_mode", "inactive_color",
    "mask", "mask_motion", "sequence", "spread", "offset", "reverse",
    "inactive", "inactive_opacity",
    "max_opacity", "min_scale", "max_scale", "label", "respect_reduced_motion",
})
IGNORED_PROPS.update({("gridora", name): GRIDORA_NO_OPS for name in dlc.gridora.MOTION_VARIANTS})

# A loadersz page *is* one semantic state, so `state` is the page, not a
# control. Native `speed` and `paused` are already replaced by `rate` and
# `playing` in configurable_props.
LOADERSZ_NO_OPS = frozenset({"state"})
IGNORED_PROPS.update({("loadersz", name): LOADERSZ_NO_OPS for name in dlc.loadersz.LOADER_STATES})

# Same for thinking_orbs: a page is one state. Native `speed` and `paused` give
# way to `rate` and `playing` in configurable_props.
IGNORED_PROPS.update({("thinking_orbs", name): frozenset({"state"}) for name in dlc.thinking_orbs.ORB_STATES})

# agent_orbs: a page is one state. `waiting` has no variant to pick, and
# `direction` only steers `using` (where it clicks, which way scroll goes).
IGNORED_PROPS.update({
    ("agent_orbs", name): frozenset({"state"})
    | (frozenset() if len(dlc.agent_orbs.ORB_VARIANTS[name]) > 1 else frozenset({"variant"}))
    | (frozenset() if name == "using" else frozenset({"direction"}))
    for name in dlc.agent_orbs.ORB_STATES
})

# A page *is* one ai_spinner `set`. start_at only moves a paused frame, and
# decorative only hides the canvas from assistive tech.
IGNORED_PROPS.update({("ai_spinner", name): frozenset({"set", "start_at", "decorative"})
                      for name in dlc.ai_spinner.SET_NAMES})
# Same for robot_heads: a page is one state, and `shape` is the control.
IGNORED_PROPS.update({("robot_heads", name): frozenset({"state"}) for name in dlc.robot_heads.ROBOT_HEAD_STATES})
# The error face is always red, whatever screen_color says.
IGNORED_PROPS[("robot_heads", "error")] = frozenset({"state", "screen_color"})
# And withicons: a page is one named loader. `label` only renames it for screen
# readers, which paints nothing to compare.
IGNORED_PROPS.update({("withicons", name): frozenset({"name", "label"}) for name in dlc.withicons.LOADERS})


# Where a spinner's own default differs from the family-wide PROP_SPECS one.
# Controls start here, so the page shows what `dlc.<family>.<Name>()` renders;
# tests/test_gallery_controls.py renders both and compares.
UPSTREAM_DEFAULTS: dict[tuple[str, str], dict[str, Any]] = {
    ("ldrs", "Ring"): {"stroke": 5, "bg_opacity": 0},
    ("ldrs", "LineSpinner"): {"stroke": 3},
    ("spinners", "ScaleLoader"): {"height": 35, "width": 4, "radius": 2},
    ("spinners", "BarLoader"): {"height": 4, "width": 100},
    **_for("spinners_react", "SpinnerCircular SpinnerCircularFixed SpinnerCircularSplit "
           "SpinnerInfinity SpinnerDiamond", {"secondary_color": "rgba(0,0,0,0.44)"}),
    ("loader_spinner", "TailSpin"): {"stroke_width": 2, "radius": 1},
    ("loader_spinner", "Oval"): {"stroke_width": 2, "secondary_color": "#4fa94d"},
    ("loader_spinner", "Rings"): {"radius": 6},
    ("loader_spinner", "BallTriangle"): {"radius": 5},
    ("loader_spinner", "Grid"): {"radius": 12.5},
    ("premium", "SpinnerCircle"): {"thickness": 4},
    ("premium", "SpinnerRing"): {"thickness": 4, "secondary_color": "rgba(0, 0, 0, 0.1)"},
    ("premium", "SpinnerDots"): {"dot_count": 8, "dot_size": 4},
    ("premium", "OrbitDots"): {"dot_count": 4, "dot_size": 8, "orbit_radius": 0.4},
    # A skeleton shimmer, so it keeps upstream's greys rather than the accent.
    ("premium", "ShimmerBox"): {"color": "#e5e7eb", "secondary_color": "#f3f4f6"},
    # The size upstream draws at with none given: its chat-avatar design.
    **{("thinking_orbs", name): {"size": 64} for name in dlc.thinking_orbs.ORB_STATES},
    **{("ai_spinner", name): {"size": 64} for name in dlc.ai_spinner.SET_NAMES},
    # The box upstream rests the robot in with no size given.
    **{("robot_heads", name): {"size": 160} for name in dlc.robot_heads.ROBOT_HEAD_STATES},
    # Wide drawings: the component's own width, where a 48px square would be a smudge.
    **{("lab", name): {"size": 64} for name in dlc.lab.SPINNERS},
}

# Props the gallery always passes, even at their default: the spinner's size
# and the accent color. Everything else is sent only once it is changed.
ALWAYS_SENT = frozenset({"size", "color"})


# Preferred control order per family (props not listed still appear after)
FAMILY_PROP_ORDER = {
    "loading_dev": ["size", "color", "rate", "playing", "easing", "cap", "sweep", "direction", "origin", "className"],
    "ldrs": ["size", "color", "rate", "playing", "stroke", "stroke_length", "bg_opacity", "className"],
    "spinners": ["size", "color", "rate", "playing", "margin", "height", "width", "radius", "bar_count", "loading", "className"],
    "spinners_react": ["size", "color", "rate", "playing", "thickness", "secondary_color", "enabled", "className"],
    "loader_spinner": [
        "size", "height", "width", "color", "playing", "secondary_color", "stroke_width",
        "stroke_width_secondary", "animation_duration", "radius", "visible", "aria_label", "className",
    ],
    "premium": [
        "size", "color", "rate", "playing", "secondary_color", "thickness", "reverse",
        "dot_count", "dot_size", "bar_count", "ring_count", "ring_gap", "alternate",
        "orbit_radius", "stagger", "visible", "className",
    ],
    "indicators": ["size", "color", "rate", "playing", "easing", "text", "text_color", "variant", "dense", "className"],
    "m3": ["size", "color", "rate", "playing", "contained", "container_color", "size_ratio", "className"],
    "epic": ["size", "color", "rate", "playing", "className"],
    "flicker": ["size", "color", "on_opacity", "off_color", "off_opacity", "rate", "playing", "variant", "rotate", "mirror", "reverse", "aria_label", "className"],
    "lab": ["size", "color", "on_opacity", "off_color", "off_opacity", "rate", "playing", "aria_label", "className"],
    "gridora": ["size", "color", "rate", "playing", "grid_size", "gap", "effect", "shape", "glow", "min_opacity", "easing", "direction", "className"],
    "loadersz": [
        "size", "color", "rate", "playing", "density", "particle_radius",
        "theme", "hue", "force_motion", "aria_label", "className",
    ],
    "thinking_orbs": ["size", "color", "rate", "playing", "theme", "dots", "dot_size", "aria_label", "className"],
    "agent_orbs": [
        "size", "color", "rate", "playing", "variant", "shape", "render", "density", "dot_size",
        "tilt", "direction", "label", "className",
    ],
    "ai_spinner": ["state", "size", "color", "rate", "playing", "theme", "aria_label", "className"],
    "robot_heads": [
        "shape", "size", "color", "trim_color", "screen_color", "rate", "playing",
        "interactive", "antenna", "floor_shadow", "seed", "aria_label", "className",
    ],
    "withicons": ["size", "color", "rate", "playing", "variant", "className"],
}


# ---------------------------------------------------------------------------
# Upstream families (credits page, overview sections, nav)
# ---------------------------------------------------------------------------

UPSTREAM_CREDITS = [
    {
        "family": "loading_dev", "npm": "loading-dev", "version": "0.3.4", "spdx": "MIT",
        "homepage": "https://loading.dev/", "repo": "https://github.com/jakubkrehel/loading",
        "blurb": "Refined, lightweight loaders from loading.dev. The family that sets the React 19 floor.",
        "status": "mvp",
    },
    {
        "family": "ldrs", "npm": "ldrs", "version": "1.1.9", "spdx": "MIT",
        "homepage": "https://uiball.com/ldrs/", "repo": "https://github.com/GriffinJohnston/ldrs",
        "blurb": "CSS-animated web-component loaders by UI Ball.",
        "status": "mvp",
    },
    {
        "family": "spinners", "npm": "react-spinners", "version": "0.17.1", "spdx": "MIT",
        "homepage": "https://www.npmjs.com/package/react-spinners",
        "repo": "https://github.com/davidhu2000/react-spinners",
        "blurb": "The classic react-spinners set, the one dash-loading-spinners also wraps.",
        "status": "mvp",
    },
    {
        "family": "spinners_react", "npm": "spinners-react", "version": "1.0.11", "spdx": "MIT",
        "homepage": "https://www.npmjs.com/package/spinners-react",
        "repo": "https://github.com/adexin/spinners-react",
        "blurb": "Lightweight SVG spinners with speed and thickness controls.",
        "status": "mvp",
    },
    {
        "family": "loader_spinner", "npm": "react-loader-spinner", "version": "8.0.2",
        "spdx": "MIT", "homepage": "https://www.npmjs.com/package/react-loader-spinner",
        "repo": "https://github.com/mhnpd/react-loader-spinner",
        "blurb": "SVG loaders sized by height and width, with stroke and radius controls.",
        "status": "mvp",
    },
    {
        "family": "premium", "npm": "premium-react-loaders", "version": "4.2.0", "spdx": "MIT",
        "homepage": "https://www.npmjs.com/package/premium-react-loaders", "repo": None,
        "blurb": "Orbit, dot and bar loaders, plus a shimmer skeleton and a success checkmark.",
        "status": "mvp",
    },
    {
        "family": "indicators", "npm": "react-loading-indicators", "version": "1.0.1",
        "spdx": "MIT", "homepage": "https://www.npmjs.com/package/react-loading-indicators",
        "repo": None,
        "blurb": "Indicators sized by token (small, medium, large), with variants and an optional label.",
        "status": "mvp",
    },
    {
        "family": "m3", "npm": "@alerix/m3-loading-indicator", "version": "1.0.5",
        "spdx": "Apache-2.0", "homepage": "https://www.npmjs.com/package/@alerix/m3-loading-indicator",
        "repo": None,
        "blurb": "The Material 3 Expressive loading indicator, a shape that morphs as it turns.",
        "status": "mvp",
    },
    {
        "family": "epic", "npm": "react-epic-spinners", "version": "0.6.0", "spdx": "MIT",
        "homepage": "https://www.npmjs.com/package/react-epic-spinners",
        "repo": "https://github.com/bondz/react-epic-spinners",
        "blurb": "Ported from epic-spinners for Vue.",
        "status": "mvp",
    },
    {
        "family": "flicker", "npm": "flicker-dot", "version": "0.1.4", "spdx": "MIT",
        "homepage": "https://flicker.laurie.fyi", "repo": "https://github.com/laurieesc/flicker-dot",
        "blurb": (
            f"Laura Escobar's flip-dot player, on {len(dlc.flicker.PRESETS)} original presets drawn by PhylaTech. "
            "dlc.flicker.Spinner(grids=...) plays frames of your own."
        ),
        "status": "mvp",
    },
    {
        "family": "gridora", "npm": "gridora", "version": "0.3.0", "spdx": "MIT",
        "homepage": "https://gridora.gabrielayer.com",
        "repo": "https://github.com/0x65dgerunner/gridora",
        "blurb": (
            f"133 motion variants of grid-dot loaders plus bitmap-font text. "
            "dlc.gridora.GridLoader(variant=...) and dlc.gridora.Text(text=...)."
        ),
        "status": "mvp",
    },
    {
        "family": "loadersz", "npm": "loadersz", "version": "0.9.0", "spdx": "MIT",
        "homepage": "https://loadersz.vercel.app",
        "repo": "https://github.com/lumberjacque/loadersz-core",
        "blurb": (
            "160 canvas-based loaders as a Web Component. "
            "Includes chart-shaped loaders (heatmap, sankey, treemap, bar chart) suited for Dash. "
            "dlc.loadersz.Loader(state=...)."
        ),
        "status": "mvp",
    },
    {
        "family": "thinking_orbs", "npm": "thinking-orbs", "version": "0.3.2", "spdx": "MIT",
        "homepage": "https://libraries.dev/orbs",
        "repo": "https://github.com/Jakubantalik/Libraries.dev/tree/main/packages/thinking-orbs",
        "blurb": (
            "Nine dotted-sphere canvas orbs for AI and agent status: working, searching, solving "
            "and six more. Monochrome until tinted. dlc.thinking_orbs.Orb(state=...)."
        ),
        "status": "mvp",
    },
    {
        "family": "ai_spinner", "npm": "@x-mesh/ai-spinner", "version": "0.3.0", "spdx": "MIT",
        "homepage": "https://x-mesh.github.io/ai-spinner/",
        "repo": "https://github.com/x-mesh/ai-spinner",
        "blurb": (
            "72 canvas style sets, each animating nine AI-activity states, in any color and size. "
            "dlc.ai_spinner.Spinner(set=..., state=...)."
        ),
        "status": "mvp",
    },
    {
        "family": "withicons", "npm": "@withicons/loaders", "version": "0.6.0", "spdx": "MIT",
        "homepage": "https://withicons.com/loaders.html",
        "repo": "https://github.com/withevergrow/withicons",
        "blurb": (
            "Fifty illustrated SVG loaders, small pictures in motion: coffee, rocket, newton-cradle, "
            "diya and more, in four of upstream's 34 art styles. Several names (spinner, ripple, orbit, "
            "dots-wave) also exist in other families; the drawings differ. "
            "dlc.withicons.Loader(name=...) and dlc.withicons.Morph(items=...)."
        ),
        "status": "mvp",
    },
    {
        "family": "lab", "npm": "dash-loading-components", "version": "0.1.2", "spdx": "MIT",
        "homepage": "https://github.com/PhylaTech/dash-loading-components",
        "repo": "https://github.com/PhylaTech/dash-loading-components",
        "blurb": (
            "PhylaTech's own SVG spinners for science waits, wrapping no upstream package: "
            "an HPLC detector trace and a 96-well plate. dlc.lab.HplcTrace and dlc.lab.WellPlate."
        ),
        "status": "mvp",
    },
    {
        "family": "robot_heads", "npm": "robot-heads", "version": "0.3.0", "spdx": "MIT",
        "homepage": "https://robot-heads.fayaz.workers.dev",
        "repo": "https://github.com/fayazara/robot-heads",
        "blurb": (
            "Glossy TV-headed canvas robots whose LED faces show what an agent is doing: four "
            "shapes, nine states. dlc.robot_heads.RobotHead(state=..., shape=...)."
        ),
        "status": "mvp",
    },
    {
        "family": "agent_orbs", "npm": "@yogesharc/thinking-orbs", "version": "0.1.2", "spdx": "MIT",
        "homepage": "https://thinkingorbs.com",
        "repo": "https://github.com/yogesharc/thinking-orbs",
        "blurb": (
            "Tintable SVG agent-status orbs: nine states, 23 variants, five shapes and eight render "
            "styles, at any size. dlc.agent_orbs.Orb(state=...). Unrelated to the thinking-orbs "
            "package behind dlc.thinking_orbs."
        ),
        "status": "mvp",
    },
    {
        "family": "ascii_reveal", "npm": "ascii-reveal", "version": "0.3.0", "spdx": "MIT",
        "homepage": "https://quanhoangindex.github.io/ascii-reveal/",
        "repo": "https://github.com/quanhoangindex/ascii-reveal",
        "blurb": (
            "A loading wrapper rather than a spinner: while a callback runs, the text and images "
            "inside scramble into ASCII glyphs, then decode back into place. Comes with a skeleton "
            "drawn in the same glyphs. dlc.ascii_reveal.Reveal(children) and dlc.ascii_reveal.Skeleton()."
        ),
        "status": "mvp",
    },
    {
        "family": "svg_spinners", "npm": "react-svg-spinners", "version": "0.3.1", "spdx": "MIT",
        "homepage": "https://www.npmjs.com/package/react-svg-spinners",
        "repo": "https://github.com/theme-park/react-svg-spinners",
        "blurb": "Not wrapped yet: its React ^18.2 peer range does not admit React 19.",
        "status": "gated",
    },
]
CREDITS_BY_FAMILY = {entry["family"]: entry for entry in UPSTREAM_CREDITS}

# Every component in nav order, for the pager and the search index
CATALOG: list[tuple[str, str]] = [
    (family, name) for family, _label, items in FAMILIES for name, _comp in items
]


# ---------------------------------------------------------------------------
# Values: controls → what the spinner is given
# ---------------------------------------------------------------------------

# What each thinking-orbs state draws, from the package's README.
THINKING_ORBS_BLURBS = {
    "working": "Particles on tilted orbits.",
    "searching": "A scan meridian sweeping a dotted globe.",
    "solving": "Bands that scramble in quarter turns, then click back into place.",
    "listening": "A waveform rolling through latitude rings.",
    "connecting": "A constellation that wires itself, packets running its edges.",
    "weaving": "Three strands plaiting around the sphere.",
    "composing": "An undulating multi-band sash.",
    "breathing": "A face-on ring slowly morphing.",
    "shaping": "A dotted outline morphing from circle to triangle to square.",
}


# What each robot-heads state shows. Several names (thinking, searching, working)
# also exist in thinking_orbs and loadersz; these describe the robot's own face,
# and the page, URL and snippet all carry the dlc.robot_heads namespace.
ROBOT_HEADS_BLURBS = {
    "idle": "The resting robot: slow blinks and the odd glance.",
    "thinking": "A pondering LED face with an amber antenna light.",
    "searching": "A scan line sweeps the robot's LED face; the antenna glows blue.",
    "listening": "An attentive face with a green antenna light.",
    "speaking": "The robot's LED mouth animates as it talks.",
    "working": "A focused face with a blue antenna light.",
    "happy": "The robot beams and bounces.",
    "error": "A crossed-out face and a red antenna light.",
    "sleeping": "The robot dozes with its screen dimmed.",
}


# What each agent-orbs state says about the agent, from the package's README.
AGENT_ORBS_BLURBS = {
    "idle": "Nothing to do; a quiet orb, with an optional blink.",
    "working": "The agent is busy: a ring of dots, or a gyro tumbling it.",
    "reasoning": "The agent is thinking it over, alone or in twins.",
    "searching": "The agent is looking something up: a lighthouse sweep over the dots.",
    "background": "Work running out of sight, as a spiral if you like.",
    "using": "The agent is driving a tool: a cursor that taps, scrolls, types, zooms, snaps or records.",
    "retrying": "Trying again, with a surge on the retry.",
    "compacting": "Squeezing its context down, or fusing it.",
    "waiting": "Waiting on someone else.",
}


def description_for(family: str, name: str, upstream: str) -> str:
    if family == "loading_dev" and name in LOADING_DEV_BLURBS:
        return LOADING_DEV_BLURBS[name]
    if family == "flicker":
        return dlc.flicker.PRESETS[name].blurb
    if family == "lab":
        return dlc.lab.SPINNERS[name]
    if family == "gridora":
        return f"The {name} grid-dot animation pattern from gridora."
    if family == "loadersz":
        return f"The {name} canvas loader from loadersz."
    if family == "thinking_orbs":
        return THINKING_ORBS_BLURBS[name]
    if family == "agent_orbs":
        return AGENT_ORBS_BLURBS[name]
    if family == "ai_spinner":
        return f"The {name} canvas style set from @x-mesh/ai-spinner, with nine states."
    if family == "robot_heads":
        return f"Robot head, {name} state. " + ROBOT_HEADS_BLURBS[name]
    if family == "withicons":
        return f"The illustrated {name} loader from @withicons/loaders, drawn as an inline SVG."
    return f"The {name} loader from {upstream}, as a Dash component."


def detail_path(family: str, name: str) -> str:
    return f"/c/{family}/{name}"


# dlc.ascii_reveal wraps content instead of drawing a spinner, so it is not in
# FAMILIES (no size, color or playing to share) and has one page of its own.
WRAPPER_PATH = "/c/ascii_reveal/Reveal"


def parse_pathname(pathname: Optional[str]) -> tuple[str, Optional[str], Optional[str]]:
    """Return (mode, family, name). mode is 'overview' | 'detail' | 'wrapper' | 'credits' | 'unknown'."""
    if not pathname or pathname == "/":
        return "overview", None, None
    pathname = unquote(pathname.rstrip("/") or "/")
    if pathname in ("/credits", "/licenses"):
        return "credits", None, None
    if pathname == WRAPPER_PATH:
        return "wrapper", None, None
    m = re.match(r"^/c/([a-z0-9_]+)/([A-Za-z0-9_-]+)$", pathname)
    if m:
        family, name = m.group(1), m.group(2)
        if (family, name) in COMPONENT_LOOKUP:
            return "detail", family, name
    return "unknown", None, None


def configurable_props(family: str, name: str, component: Callable) -> list[str]:
    """Dash-exposed props that make sense as controls for this spinner.

    Upstream tempo and pause props give way to the contract's `rate` and
    `playing`; a family with no tempo prop shows no rate control.
    """
    try:
        available = list(component().available_properties)
    except Exception:
        available = []
    props = [p for p in available if p not in SKIP_UI_PROPS]

    # loading_dev: only show easing/cap when the wrapper actually exposes them
    if family == "loading_dev":
        if name not in LOADING_DEV_EASING:
            props = [p for p in props if p != "easing"]
        if name not in LOADING_DEV_CAP:
            props = [p for p in props if p != "cap"]

    replaced = NATIVE_PLAY_PROPS | (frozenset() if family in RATELESS_FAMILIES else NATIVE_TEMPO_PROPS)
    props = [p for p in props if p not in replaced]
    if family in RATELESS_FAMILIES:
        props.remove("rate")

    ignored = IGNORED_PROPS.get((family, name), frozenset())
    props = [p for p in props if p not in ignored]

    order = [p for p in FAMILY_PROP_ORDER.get(family, []) if p in props]
    return order + [p for p in props if p not in order]


def default_values(family: str, name: str, props: list[str]) -> dict[str, Any]:
    """What each control starts at: the spinner's own default where known."""
    overrides = UPSTREAM_DEFAULTS.get((family, name), {})
    values: dict[str, Any] = {}
    for p in props:
        if p in overrides:
            values[p] = overrides[p]
        elif family == "indicators" and p == "size":
            values[p] = "medium"
        elif p == "size" and uses_size_presets(family, props):
            values[p] = SIZE_PRESET_DEFAULT
        else:
            spec = prop_spec(family, p, name)
            values[p] = spec["default"] if spec else None
    return values


def sent_values(family: str, name: str, values: dict[str, Any]) -> dict[str, Any]:
    """The props the spinner is given: size and color, plus every control
    that has moved off the spinner's own default.

    Leaving the rest out is what makes the preview, the snippets and the
    overview card render exactly what `dlc.<family>.<Name>()` does.
    """
    defaults = default_values(family, name, list(values))
    # loadersz color/hue are palette overrides. Sending the gallery accent
    # would recolour every state and make the hue control a no-op.
    # thinking-orbs is stock grey until tinted, so its color is sent only once set.
    keep = frozenset({"size"}) if family in ("loadersz", "thinking_orbs", "ai_spinner", "robot_heads") else ALWAYS_SENT
    return {
        k: v
        for k, v in values.items()
        if k in keep or (v != defaults.get(k) and v not in ("", None))
    }


def instantiate(family: str, name: str, values: dict[str, Any]):
    """Live preview: exactly the call the snippet shows."""
    try:
        return COMPONENT_LOOKUP[(family, name)](**values)
    except Exception as exc:
        return html.Div(f"error: {exc}", className="dlc-error")


def format_py_value(v: Any) -> str:
    if isinstance(v, bool):
        return "True" if v else "False"
    if isinstance(v, str):
        return f'"{v}"'
    if isinstance(v, float) and v == int(v):
        return f"{v:.1f}"  # keep relative speed readable as 1.0, not 1
    return repr(v)


# Every snippet the gallery renders goes through Black, at a width that fits
# the demo card's code panel without soft wrapping.
SNIPPET_LINE_LENGTH = 64


def format_python_snippet(source: str, line_length: int = SNIPPET_LINE_LENGTH) -> str:
    """Format displayed Python with Black without making the gallery fragile."""
    if black is None:
        logger.warning("Black is unavailable; displaying an unformatted snippet")
        return source
    try:
        return black.format_str(source, mode=black.Mode(line_length=line_length))
    except Exception:
        logger.warning("Black failed to format gallery snippet; using raw source", exc_info=True)
        return source


def call_signature(family: str, name: str) -> tuple[str, dict[str, Any]]:
    """The dotted callable a gallery entry is, and the props that pick it.

    Every family but gridora exposes one callable per entry. gridora has one
    GridLoader and picks the animation with `variant`, so the entry name is a
    prop value rather than an attribute of the namespace.
    """
    if family == "gridora":
        return f"dlc.{family}.GridLoader", {"variant": name}
    if family == "loadersz":
        return f"dlc.{family}.Loader", {"state": name}
    if family in ("thinking_orbs", "agent_orbs"):
        return f"dlc.{family}.Orb", {"state": name}
    if family == "ai_spinner":
        return f"dlc.{family}.Spinner", {"set": name}
    if family == "robot_heads":
        return f"dlc.{family}.RobotHead", {"state": name}
    if family == "withicons":
        return f"dlc.{family}.Loader", {"name": name}
    return f"dlc.{family}.{name}", {}


def build_snippet(family: str, name: str, values: dict[str, Any], line_length: int = SNIPPET_LINE_LENGTH) -> str:
    call, picked = call_signature(family, name)
    parts = [f"{k}={format_py_value(v)}" for k, v in {**picked, **values}.items()]
    return format_python_snippet(
        f"import dash_loading_components as dlc\n\n{call}({', '.join(parts)})\n", line_length
    )


# Loaders whose animation sweeps well past their own box. Shrinking `size`
# either does not help (react-loading-indicators takes size tokens, not
# pixels) or leaves the loader too small to read, so scale the whole preview
# down instead: same proportions, just fitted to the card. The clipping test
# in tests/test_gallery_overview.py keeps these honest.
OVERVIEW_SCALE: dict[tuple[str, str], float] = {
    ("spinners", "PropagateLoader"): 0.7,
    ("spinners", "GridLoader"): 0.7,
    ("indicators", "LifeLine"): 0.8,
    ("epic", "HollowDotsSpinner"): 0.5,
}

# Card size overrides: the card shows the page's defaults at a size that fits.
OVERVIEW_SIZE: dict[tuple[str, str], dict[str, Any]] = {
    **_for("indicators", " ".join(n for n, _ in FAMILY_LOOKUP["indicators"][1]),
           {"size": "small"}),
    # The head draws past its box (hops, glow, shadow): shrink it so the card's clip spares it.
    **{("robot_heads", name): {"size": 72} for name in dlc.robot_heads.ROBOT_HEAD_STATES},
}


# Card values scaled to the 20px brand mark. Loaders that size by token or
# aspect (indicators, ShimmerBox, BarLoader) get their own numbers; the rest
# take size=20 and, where their motion spills past the slot, a scale.
MARK_SIZE = 20
MARK_VALUES: dict[tuple[str, str], dict[str, Any]] = {
    ("premium", "ShimmerBox"): {"size": 10},
    ("spinners", "BarLoader"): {"width": 40, "height": 3},
}
# Measured: 22px over the widest ink each loader paints across a full cycle,
# so the mark never clips mid-animation. tests/test_gallery_overview.py::
# test_brand_marks_do_not_clip re-measures and names any that need a value.
MARK_SCALE: dict[str, float] = {
    "epic/HollowDotsSpinner": 0.21,
    "epic/OrbitSpinner": 0.77,
    "epic/RadarSpinner": 0.83,
    "epic/SemipolarSpinner": 0.79,
    "indicators/Atom": 0.3,
    "indicators/BlinkBlur": 0.15,
    "indicators/Commet": 0.26,
    "indicators/FourSquare": 0.34,
    "indicators/LifeLine": 0.13,
    "indicators/Mosaic": 0.36,
    "indicators/OrbitProgress": 0.25,
    "indicators/Riple": 0.36,
    "indicators/Slab": 0.27,
    "indicators/ThreeDot": 0.41,
    "indicators/TrophySpin": 0.45,
    "ldrs/Ring": 0.76,
    "loader_spinner/Hourglass": 0.76,
    "loading_dev/Atom": 0.79,
    "loading_dev/Comet": 0.76,
    "loading_dev/Gather": 0.9,
    "loading_dev/Orbit": 0.9,
    "premium/AtomLoader": 0.85,
    "premium/BouncingDots": 0.47,
    "premium/ButtonSpinner": 0.76,
    "premium/OrbitDots": 0.54,
    "premium/OrbitRings": 0.76,
    "premium/PulseDots": 0.47,
    "premium/SpinnerBars": 0.82,
    "premium/SpinnerCircle": 0.76,
    "premium/SpinnerRing": 0.76,
    "spinners/BarLoader": 0.53,
    "spinners/BeatLoader": 0.49,
    "spinners/ClipLoader": 0.8,
    "spinners/GridLoader": 0.31,
    "spinners/MoonLoader": 0.58,
    "spinners/PropagateLoader": 0.12,
    "spinners/PulseLoader": 0.48,
    "spinners/RingLoader": 0.81,
    "spinners/ScaleLoader": 0.24,
    "spinners/SyncLoader": 0.34
}


def brand_mark_values(family: str, name: str) -> dict[str, Any]:
    values = {k: v for k, v in overview_values(family, name).items() if k not in ("size", "height", "width")}
    if family == "indicators":
        values["size"] = "small"
    else:
        values["size"] = MARK_SIZE
    values.update(MARK_VALUES.get((family, name), {}))
    return values


# Loaders whose motion sweeps many times their own body (dots propagating
# sideways, a heartbeat trace). Fitted to the slot they are a few pixels of
# smear, so the mark skips them.
MARK_SKIP = {
    ("spinners", "PropagateLoader"),
    ("indicators", "LifeLine"),
    ("indicators", "BlinkBlur"),
    ("epic", "HollowDotsSpinner"),
    # 160 canvases the library never stops animating, even when hidden.
    *(("loadersz", state) for state in dlc.loadersz.LOADER_STATES),
    # Canvases too, and the orbs have no 20px design that reads as a mark.
    *(("thinking_orbs", state) for state in dlc.thinking_orbs.ORB_STATES),
    # Animated from JS on every frame, and paused only by the visibility observer.
    *(("agent_orbs", state) for state in dlc.agent_orbs.ORB_STATES),
    # 72 more canvases that animate while the page is open.
    *(("ai_spinner", name) for name in dlc.ai_spinner.SET_NAMES),
    # Canvas too, and a head's hops and glow reach far past a 20px slot.
    *(("robot_heads", state) for state in dlc.robot_heads.ROBOT_HEAD_STATES),
    # Pictures, not marks: at 22px a coffee cup is a smudge.
    *(("withicons", name) for name in dlc.withicons.LOADERS),
}


MARKS_PER_FAMILY = 2


def build_brand_mark() -> html.Span:
    """A few loaders per family, stacked; assets/gallery.js shows a random one at a
    time. Stacking the whole catalog put ~9,000 hidden elements in the header and
    cost seconds of main-thread time on every load; search rows for a loader not
    here show its family icon."""
    marks = []
    taken: dict[str, int] = {}
    for family, name in CATALOG:
        if (family, name) in MARK_SKIP or taken.get(family, 0) >= MARKS_PER_FAMILY:
            continue
        taken[family] = taken.get(family, 0) + 1
        scale = MARK_SCALE.get(f"{family}/{name}")
        node = instantiate(family, name, brand_mark_values(family, name))
        marks.append(html.Span(
            node, className="dlc-mark", title=call_signature(family, name)[0], hidden=True,
            style={"--mark-scale": scale} if scale else None,
            **{"data-family": family, "data-name": name},
        ))
    return html.Span(marks, className="dlc-brand-mark", **{"aria-hidden": "true"})


# Hero carousel: one slide per featured loader, snippet beside the loader.
# A curated handful, not the catalog: every highlighted snippet is DOM.
FEATURED: list[tuple[str, str, dict[str, Any]]] = [
    ("loading_dev", "Dual", {"rate": 1.5}),
    ("ldrs", "Helix", {}),
    ("premium", "OrbitRings", {"ring_count": 4}),
    ("loading_dev", "Cascade", {"cap": "flat"}),
    ("spinners", "HashLoader", {}),
    ("indicators", "Mosaic", {}),
    ("m3", "LoadingIndicator", {}),
    ("loading_dev", "Blocks", {"sweep": "columns"}),
    ("spinners_react", "SpinnerDiamond", {"thickness": 140}),
    ("epic", "TrinityRingsSpinner", {}),
    ("loader_spinner", "DNA", {}),
    ("ldrs", "Mirage", {}),
    ("flicker", "Mycelium", {}),
    ("gridora", "orbit", {}),
]


def build_hero_carousel() -> html.Div:
    slides = []
    for i, (family, name, extras) in enumerate(FEATURED):
        values = {"size": 48, "color": DEFAULT_COLOR, **extras}
        slides.append(html.Div(
            [
                # Wide enough that every featured call stays on one line, so
                # the slides are all the same height and nothing below jumps.
                dmc.CodeHighlight(code=build_snippet(family, name, values, 88).rstrip(),
                                  language="python", className="dlc-hero-code"),
                dcc.Link(
                    [
                        html.Div(instantiate(family, name, {**values, "size": 64}), className="dlc-hero-loader"),
                        html.Div([html.Span(f"dlc.{family}.", className="dlc-hero-ns"),
                                  html.Strong(call_signature(family, name)[0].rsplit(".", 1)[1])],
                                 className="dlc-hero-name"),
                    ],
                    href=detail_path(family, name),
                    className="dlc-hero-stage",
                ),
            ],
            className="dlc-slide",
            # The first slide is shown from the start, so the carousel has its
            # height before gallery.js runs and nothing below it shifts.
            hidden=i > 0,
        ))
    return html.Div(
        [
            html.Div(slides, className="dlc-carousel", id="hero-carousel"),
            html.Div(
                [
                    html.Button(icon("chevron", "dlc-flip"), className="dlc-carousel-btn", type="button",
                                **{"data-step": "-1", "aria-label": "Previous loader"}),
                    html.Span(className="dlc-carousel-dots", **{"aria-hidden": "true"}),  # indicator only
                    html.Button(icon("chevron"), className="dlc-carousel-btn", type="button",
                                **{"data-step": "1", "aria-label": "Next loader"}),
                ],
                className="dlc-carousel-nav",
            ),
        ],
        className="dlc-hero-carousel",
    )


def overview_values(family: str, name: str) -> dict[str, Any]:
    """Exactly what the component page starts with, sized for the card."""
    props = configurable_props(family, name, COMPONENT_LOOKUP[(family, name)])
    values = sent_values(family, name, default_values(family, name, props))
    values.update(OVERVIEW_SIZE.get((family, name), {}))
    return values



# ---------------------------------------------------------------------------
# Layout builders (dash-mantine-components)
# ---------------------------------------------------------------------------

THEME = {
    "primaryColor": "orange",
    "defaultRadius": "md",
    "fontFamily": "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
    "fontFamilyMonospace": "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace",
    "headings": {"fontWeight": "650"},
}

HEADER_HEIGHT = 60
NAVBAR_WIDTH = 280


def icon(name: str, className: str = "") -> html.Span:
    """One mask-image SVG from assets/icons, painted in currentColor."""
    return html.Span(className=f"dlc-icon dlc-icon-{name} {className}".strip(), **{"aria-hidden": "true"})


def external_link(children, href: str, **kwargs) -> dmc.Anchor:
    return dmc.Anchor(children, href=href, target="_blank", **kwargs)


def uses_size_presets(family: str, props: list[str]) -> bool:
    """Prefer Small/Medium/Large presets when size is a numeric px prop."""
    return "size" in props and family not in ("indicators", "loader_spinner")


def search_index() -> list[dict[str, str]]:
    """Everything the header search can jump to, read by assets/gallery.js."""
    entries = [
        {"title": name, "group": f"dlc.{key}", "href": detail_path(key, name)}
        for key, name in CATALOG
    ]
    entries += [
        {"title": label, "group": "Library", "href": f"/#family-{key}"}
        for key, label, _items in FAMILIES
    ]
    entries += [
        {"title": "Reveal", "group": "dlc.ascii_reveal", "href": WRAPPER_PATH},
        {"title": "Skeleton", "group": "dlc.ascii_reveal", "href": f"{WRAPPER_PATH}#section-skeleton"},
        {"title": "ascii-reveal", "group": "Library", "href": "/#family-ascii_reveal"},
    ]
    entries += [
        {"title": "Overview", "group": "Page", "href": "/"},
        {"title": "Credits & Licenses", "group": "Page", "href": "/credits"},
    ]
    return entries


def build_header() -> dmc.AppShellHeader:
    version = dlc.__version__
    return dmc.AppShellHeader(
        dmc.Group(
            [
                dmc.Group(
                    [
                        dmc.Burger(id="nav-burger", size="sm", hiddenFrom="sm",
                                   **{"aria-label": "Toggle navigation"}),
                        dmc.Anchor(
                            [
                                build_brand_mark(),
                                html.Span("dash-loading-components", className="dlc-brand-name"),
                            ],
                            href="/",
                            underline="never",
                            className="dlc-brand",
                            **{"aria-label": "dash-loading-components, home"},
                        ),
                        # Unreleased builds carry 0.0.0, which reads as broken.
                        *([dmc.Badge(f"v{version}", variant="light", visibleFrom="xs")]
                          if version != "0.0.0" else []),
                    ],
                    gap="sm",
                    wrap="nowrap",
                ),
                dmc.Group(
                    [
                        # Not dmc.Select: it is a value picker, not a navigator. This
                        # input filters the whole catalogue and links to a page, with the
                        # Cmd/Ctrl-K shortcut and keyboard walking, all in assets/gallery.js.
                        # (Mantine 3 popovers place fine on React 19; that is not why.)
                        html.Div(
                            [
                                icon("search", "dlc-search-icon"),
                                # dcc.Input takes no ARIA props; gallery.js adds the
                                # combobox attributes on load.
                                dcc.Input(id="site-search", type="search", placeholder="Search",
                                          autoComplete="off", className="dlc-search-input"),
                                dmc.Kbd(
                                    [html.Span("⌘", className="dlc-mod-mac"),
                                     html.Span("Ctrl", className="dlc-mod-other"), " K"],
                                    size="xs", className="dlc-kbd",
                                ),
                                html.Div(id="site-search-results", role="listbox",
                                         className="dlc-search-results", hidden=True),
                                html.Div(id="site-search-index", hidden=True,
                                         **{"data-index": json.dumps(search_index())}),
                            ],
                            className="dlc-search",
                        ),
                        external_link(
                            # Iconify's line-md set: the octocat draws itself in, the
                            # theme icon morphs sun <-> moon on every switch.
                            dmc.ActionIcon(DashIconify(icon="line-md:github-loop", width=20),
                                           variant="default", size="lg",
                                           **{"aria-label": "Source on GitHub"}),
                            REPO_URL,
                        ),
                        dmc.ColorSchemeToggle(
                            lightIcon=DashIconify(icon="line-md:sunny-outline-to-moon-alt-loop-transition", width=20),
                            darkIcon=DashIconify(icon="line-md:moon-alt-to-sunny-outline-loop-transition", width=20),
                            variant="default",
                            size="lg",
                            **{"aria-label": "Toggle color scheme"},
                        ),
                    ],
                    gap="xs",
                    wrap="nowrap",
                ),
            ],
            justify="space-between",
            h="100%",
            px="md",
            wrap="nowrap",
        )
    )


def build_navbar() -> dmc.AppShellNavbar:
    """Static navbar; NavLink `active="exact"` follows the URL on its own."""
    sections = [
        dmc.NavLink(label="Overview", href="/", leftSection=icon("overview"), active="exact"),
        dmc.NavLink(label="ASCII reveal", href=WRAPPER_PATH, leftSection=icon("ascii_reveal"),
                    active="exact", description="Loading wrapper and skeleton"),
        # Straight to the GitHub issue form: the template asks for the package,
        # license and React peer range, which is what deciding a wrap needs.
        dmc.NavLink(label="Request a library", href=ISSUE_REQUEST_URL, target="_blank",
                    leftSection=icon("request"), rightSection=icon("external", "dlc-nav-ext"),
                    description="Yours, or one you use"),
        dmc.NavLink(label="Credits & Licenses", href="/credits", leftSection=icon("credits"),
                    active="exact"),
    ]
    for key, label, items in FAMILIES:
        def link(name: str) -> dmc.NavLink:
            return dmc.NavLink(label=name, href=detail_path(key, name), active="exact",
                               className="dlc-nav-link")

        categories = family_categories(key, items)
        if categories:
            body = [
                html.Details(
                    [html.Summary([icon("chevron", "dlc-nav-chevron"), html.Span(title, style={"flex": 1}),
                                   html.Span(str(len(names)), className="dlc-tabular")],
                                  className="dlc-nav-cat-title"),
                     *map(link, names)],
                    className="dlc-nav-cat",
                )
                for title, _note, names in categories
            ]
        else:
            body = [link(name) for name, _comp in items]
        # Closed until the page is in the family: assets/gallery.js opens the
        # family and category holding the current link.
        sections.append(
            html.Details(
                [
                    html.Summary(
                        [icon(key), dmc.Text(label, size="xs", fw=600, tt="uppercase", c="dimmed",
                                              className="dlc-nav-label"),
                         dmc.Divider(style={"flex": 1, "minWidth": 12}),
                         dmc.Text(str(len(items)), size="xs", c="dimmed", className="dlc-tabular"),
                         icon("chevron", "dlc-nav-chevron")],
                        className="dlc-nav-section", title=label,
                    ),
                    *body,
                ],
                className="dlc-nav-family",
            )
        )
    return dmc.AppShellNavbar(
        dmc.ScrollArea(sections, type="scroll", className="dlc-nav-scroll"),
        id="dlc-navbar",
    )


def build_footer() -> html.Footer:
    return html.Footer(
        dmc.Group(
            [
                dmc.Text(["Made with care by ", external_link("PhylaTech", "https://github.com/PhylaTech")],
                         size="sm", c="dimmed"),
                dmc.Text(["Built on ", external_link("Plotly Dash", "https://dash.plotly.com"), " and ",
                          external_link("Dash Mantine Components", "https://www.dash-mantine-components.com")],
                         size="sm", c="dimmed"),
                dmc.Anchor("Credits & Licenses", href="/credits", size="sm"),
            ],
            gap="lg",
        ),
        className="dlc-footer",
    )


def make_overview_card(family: str, name: str) -> dmc.Anchor:
    node = instantiate(family, name, overview_values(family, name))
    scale = OVERVIEW_SCALE.get((family, name))
    if scale is not None:
        node = html.Div(node, style={"transform": f"scale({scale})"})
    return dmc.Anchor(
        [html.Div(node, className="preview"), html.Div(name, className="name")],
        href=detail_path(family, name),
        underline="never",
        className="dlc-card",
        **{"data-family": family, "data-name": name},
    )


def family_categories(key: str, items: list[tuple[str, Callable]]) -> list[tuple[str, str, list[str]]]:
    """(title, note, names) per category for the families that group their
    loaders (flicker, gridora, loadersz); empty for the rest."""
    names = [n for n, _c in items]
    if key == "flicker":
        categories, category_of = dlc.flicker.CATEGORIES, lambda n: dlc.flicker.PRESETS[n].category
    elif key == "gridora":
        categories, category_of = dlc.gridora.CATEGORIES, dlc.gridora.VARIANT_CATEGORY.get
    elif key == "loadersz":
        categories, category_of = dlc.loadersz.CATEGORIES, dlc.loadersz.STATE_CATEGORY.get
    else:
        return []
    grouped = [(title, note, [n for n in names if category_of(n) == category])
               for category, (title, note) in categories.items()]
    return [g for g in grouped if g[2]]


def family_grids(key: str, items: list[tuple[str, Callable]]) -> list:
    """One grid of cards, or one per category for the families that have them."""
    categories = family_categories(key, items)
    if not categories:
        return [html.Div([make_overview_card(key, n) for n, _c in items], className="dlc-grid")]
    grids = []
    for i, (title, note, names) in enumerate(categories):
        grids += [
            dmc.Group([dmc.Text(title, size="sm", fw=600), dmc.Text(note, size="sm", c="dimmed")],
                      gap=6, className="dlc-subfamily is-first" if i == 0 else "dlc-subfamily"),
            html.Div([make_overview_card(key, n) for n in names], className="dlc-grid"),
        ]
    return grids


def build_overview() -> html.Div:
    sections = []
    for key, label, items in FAMILIES:
        credit = CREDITS_BY_FAMILY[key]
        sections.append(
            html.Section(
                [
                    dmc.Group(
                        [
                            dmc.Title([icon(key), label], order=2, className="dlc-family-title"),
                            dmc.Code(f"dlc.{key}"),
                            dmc.Badge(str(len(items)), variant="light", color="gray", radius="sm",
                                      className="dlc-tabular"),
                            external_link([credit["npm"], icon("external")], credit["homepage"],
                                          size="sm", c="dimmed", className="dlc-family-link"),
                        ],
                        gap="sm",
                        align="center",
                    ),
                    dmc.Text(credit["blurb"], c="dimmed", size="sm", mt=6, mb="md"),
                    # Only the first family builds its cards up front: ~600 live
                    # spinners on first load cost seconds of main-thread time. The
                    # rest stand as ghost cards (same grid, so no layout shift) and
                    # fill in when assets/gallery.js sees them near the viewport.
                    html.Div(
                        family_grids(key, items) if key == FAMILIES[0][0] else
                        html.Div([html.Div(className="dlc-card dlc-ghost") for _ in items],
                                 className="dlc-grid", **{"aria-hidden": "true"}),
                        id={"type": "family-body", "key": key},
                        **({} if key == FAMILIES[0][0] else {"className": "dlc-lazy", "data-key": key}),
                    ),
                    *([] if key == FAMILIES[0][0] else [dcc.Store(id={"type": "family-lazy", "key": key}, data=0)]),
                ],
                id=f"family-{key}",
                className="dlc-family",
            )
        )
    return html.Div(
        [
            html.Section(
                [
                    dmc.Title(["Loading,", html.Br(), html.Span("made beautiful for Dash.")],
                              order=1, className="dlc-hero-title"),
                    dmc.Text(
                        f"{len(CATALOG)} loading indicators from {len(FAMILIES)} React libraries, "
                        "as Dash components that all speak the same size, color, rate and playing.",
                        c="dimmed", size="lg", maw=560, className="dlc-hero-lede",
                    ),
                    # CodeHighlight loads as an async chunk; the slot holds its height
                    # so the carousel and everything below do not drop when it arrives.
                    html.Div(
                        dmc.CodeHighlight(code="pip install dash-loading-components", language="bash",
                                          className="dlc-install", maw=560),
                        className="dlc-install-slot",
                    ),
                    build_hero_carousel(),
                ],
                className="dlc-hero",
            ),
            *sections,
            build_wrapper_teaser(),
            build_footer(),
        ],
        className="dlc-page",
    )


@callback(
    Output({"type": "family-body", "key": MATCH}, "children"),
    Input({"type": "family-lazy", "key": MATCH}, "data"),
    prevent_initial_call=True,
)
def fill_family(data):
    """Build one family's cards once its ghost grid scrolls near the viewport."""
    key = ctx.triggered_id["key"]
    if not data:
        return no_update
    return family_grids(key, FAMILY_LOOKUP[key][1])


def section_title(prop: str) -> str:
    return PROP_SECTION_TITLES.get(prop, prop)


AI_SPINNER_COPY = {
    "state": "What the AI is doing. Every style set animates the same nine states.",
    "size": (
        "The canvas side in pixels, any size. Below 32 the set switches to its own coarser compact "
        "design instead of scaling the large one down. Defaults to 64."
    ),
    "color": "Any CSS color for the ink. Empty follows theme.",
    "theme": (
        "Ink when no color is set. Auto uses the CSS color of the page, so it follows light and "
        "dark; light and dark pin it."
    ),
}

THINKING_ORBS_COPY = {
    "size": (
        "The orb's side in pixels. Upstream has three designs, at 64, 32 and 20, and no sizes between: "
        "the nearest one is drawn and scaled to this size, so 48 is the 64 design a little smaller, "
        "and anything above 64 upscales it and softens. Defaults to 64."
    ),
    "color": (
        "Tints the ink, as #rgb, #rrggbb or rgb(r, g, b); other CSS color syntax is ignored. The depth "
        "shading is kept on the tint. Empty keeps the stock monochrome ink."
    ),
    "theme": (
        "Dark is light ink for dark pages, light is dark ink for light pages. Auto follows an ancestor "
        "data-theme or dark/light class, the Mantine color scheme, or else the operating system."
    ),
    "dots": "Dot-count multiplier, keeping the state's balance. 1 is the tuned look.",
    "dot_size": "Dot-radius multiplier. 1 is the tuned look; below reads finer, above bolder.",
}


ROBOT_HEADS_COPY = {
    "shape": "The head's outline. Every shape carries the same screen, ears and antenna.",
    "size": (
        "The box the robot rests in, in pixels. Hops, the antenna glow and the floor shadow draw "
        "past it, so leave room around the component. Defaults to 160."
    ),
    "color": "Colour of the shell. Defaults to upstream's glossy blue.",
    "trim_color": "Colour of the ears and the antenna's collar. Defaults to a pale steel.",
    "screen_color": "Colour of the LEDs on the screen. Defaults to a cool white.",
    "interactive": "The eyes and head follow the pointer, and a click makes the robot hop and spin.",
    "antenna": "Show the antenna's stem and light. Off, the head grows to fill the room: suits small sizes.",
    "floor_shadow": "Draw the soft shadow on the floor under the head.",
    "seed": "0 to 1. Offsets the blinks and glances so a row of heads does not move in unison.",
}


AGENT_ORBS_COPY = {
    "size": "The orb's side in pixels. Upstream tunes every orb to read at 20; larger sizes simply draw more detail.",
    "color": "Any CSS color. The orb draws in the text color, so this is the CSS color of its wrapper.",
    "variant": "Which look of the state; Default is the state's own. Each state has its own set.",
    "shape": "The form the dots sit on. Sphere is the default; the others are opt-in upstream.",
    "render": "How each dot is drawn. Halftone, lines and vertical lines are flat screens toned by the orb beneath, so Tilt does nothing to them.",
    "density": "How many dots, as a multiple of the tuned count. 1 is the tuned look.",
    "dot_size": "How big each dot is, as a multiple of the tuned size. 1 is the tuned look.",
    "tilt": "How far the orb is seen from above, in degrees: 0 side on, 90 straight down. Upstream's look is 20.",
    "direction": "Where the cursor clicks, or which way scroll goes, as a page does. Empty goes anywhere.",
    "label": "What screen readers announce, like Thinking. Empty hides the orb from them.",
}


def section_copy(family: str, prop: str) -> str:
    if family == "agent_orbs" and prop in AGENT_ORBS_COPY:
        return AGENT_ORBS_COPY[prop]
    if family == "indicators" and prop == "size":
        return "A size token: small, medium or large."
    if family == "indicators" and prop == "easing":
        return "The CSS easing of each cycle. Empty keeps the curve each indicator is designed with."
    if family == "flicker" and prop == "variant":
        return ("The grid the loop plays on: the full 7×7, only its inner 5×5 for bigger dots, "
                "or padded out to 9×9 with a ring of unlit dots for smaller ones.")
    if family == "gridora" and prop == "easing":
        return "The CSS timing function each cell animates on."
    if family == "gridora" and prop == "direction":
        return ("CSS animation-direction for the cells: normal plays each cycle forwards, "
                "reverse plays it backwards, alternate turns round every other cycle.")
    if family == "loadersz" and prop == "hue":
        return ("A single hue from 0 to 360 that recolours every particle. -1 keeps the "
                "loader's native palette. color overrides hue when both are set.")
    if family == "loadersz" and prop == "color":
        return ("A CSS colour that recolours every particle. Empty keeps the loader's "
                "native palette. When set, it overrides hue.")
    if family == "withicons" and prop == "variant":
        return ("The art style. Upstream has 34; this build ships line (outlined), duo, sketch and "
                "pixel to keep the bundle small.")
    if family == "thinking_orbs":
        copy = THINKING_ORBS_COPY.get(prop)
        if copy:
            return copy
    if family == "ai_spinner":
        copy = AI_SPINNER_COPY.get(prop)
        if copy:
            return copy
    if family == "robot_heads" and prop in ROBOT_HEADS_COPY:
        return ROBOT_HEADS_COPY[prop]
    return PROP_SECTION_COPY.get(prop, f"Configurable `{prop}` for this wrapper.")


def workbench_control(prop: str, value: Any, family: str, props: list[str], name: str):
    """One control in the demo card. Switches report `checked`, the rest `value`."""
    label = section_title(prop)
    spec = prop_spec(family, prop, name) or {"kind": "text", "default": ""}
    presets = prop == "size" and (family == "indicators" or uses_size_presets(family, props))
    kind = "size" if presets and family != "indicators" else "segmented" if presets else spec["kind"]
    ctrl_id = {"type": "prop-ctrl", "prop": prop, "kind": kind}

    def segmented(options: list[tuple[str, str]], current: str):
        return dmc.Stack(
            [dmc.Text(label, size="sm", fw=500),
             dmc.SegmentedControl(id=ctrl_id, data=[{"label": l, "value": v} for l, v in options],
                                  value=current, fullWidth=True, size="xs")],
            gap=4,
        )

    if family == "indicators" and prop == "size":
        return segmented([("Small", "small"), ("Medium", "medium"), ("Large", "large")], value)
    if prop == "size" and uses_size_presets(family, props):
        # The number field is the control the callbacks read; the presets are
        # shortcuts into it, and highlight only while it holds one of them
        # (assets/gallery.js syncSize keeps the two in step).
        current = int(value) if value not in (None, "") else SIZE_PRESET_DEFAULT
        return dmc.Stack(
            [dmc.Group(
                [dmc.Text(label, size="sm", fw=500),
                 html.Label(
                     [dcc.Input(id=ctrl_id, type="number", value=current, min=SIZE_MIN, max=SIZE_MAX,
                                step=1, debounce=0.4, className="dlc-size-field"),
                      html.Span("px", className="dlc-size-unit", **{"aria-hidden": "true"}),
                      html.Span("Custom size in pixels", className="dlc-sr-only")],
                     className="dlc-size-input")],
                justify="space-between", wrap="nowrap"),
             dmc.SegmentedControl(
                 id={"type": "size-preset", "prop": prop},
                 data=[{"label": l, "value": str(v)} for l, v in SIZE_PRESETS],
                 value=str(current) if current in SIZE_PRESET_VALUES else None,
                 fullWidth=True, size="xs")],
            gap=6,
        )

    if kind == "slider":
        current = value if value is not None else spec["default"]
        return dmc.Stack(
            [dmc.Group([dmc.Text(label, size="sm", fw=500),
                        dmc.Text(f"{current:g}", id={"type": "prop-readout", "prop": prop},
                                 size="xs", c="dimmed", className="dlc-tabular")],
                       justify="space-between"),
             # dcc, not dmc.Slider: Mantine's thumb tracks the pointer through
             # a ref React 19 never gives it, leaving keyboard-only sliders.
             dcc.Slider(id=ctrl_id, min=spec["min"], max=spec["max"], step=spec["step"],
                        value=current, marks=None, tooltip=None, updatemode="drag",
                        allow_direct_input=False, className="dlc-ctrl-slider")],
            gap=6,
        )
    if kind == "color":
        # The browser's own picker behind a swatch, beside a text field that
        # takes any CSS color (dmc.ColorInput's popover has the same React 19
        # positioning problem as the search). assets/gallery.js keeps the
        # three in step.
        hex_value = value if re.fullmatch(r"#[0-9a-fA-F]{6}", value or "") else "#000000"
        return dmc.Stack(
            [
                dmc.Text(label, size="sm", fw=500),
                html.Div(
                    [
                        html.Label(
                            dcc.Input(
                                id={"type": "color-swatch", "prop": prop},
                                type="color", value=hex_value, className="dlc-color-picker",
                            ),
                            id={"type": "color-chip", "prop": prop},
                            className="dlc-color-chip",
                            style={"--chip": value or "transparent"},
                        ),
                        dcc.Input(
                            id=ctrl_id, type="text", value=value or "", placeholder="Default",
                            debounce=True, spellCheck=False, className="dlc-color-text",
                        ),
                    ],
                    className="dlc-color-input",
                ),
            ],
            gap=4,
        )
    if kind == "enum":
        opts = spec["options"]
        labels = spec.get("labels") or {o: o for o in opts}
        # SegmentedControl only carries strings; _coerce_control_value maps them back.
        return segmented([(labels[o], str(o)) for o in opts], str(value if value in opts else spec["default"]))
    if kind == "dropdown":
        return dmc.Stack(
            [dmc.Text(label, size="sm", fw=500),
             dcc.Dropdown(id=ctrl_id, options=spec["options"], value=value,
                          clearable=spec["default"] is None, searchable=False,
                          placeholder="Default", className="dlc-ctrl-dropdown")],
            gap=4,
        )
    if kind == "bool":
        return dmc.Switch(id={"type": "prop-switch", "prop": prop}, label=label,
                          checked=bool(value), size="sm")
    return dmc.TextInput(id=ctrl_id, label=label, value=value or "",
                         placeholder=spec.get("placeholder", ""), debounce=400, size="sm")


def build_prop_doc_section(family: str, prop: str, default: Any) -> html.Section:
    meta = [dmc.Code(prop)]
    if prop not in ALWAYS_SENT and default not in ("", None):
        meta += [dmc.Text("default", size="xs", c="dimmed"), dmc.Code(format_py_value(default))]
    return html.Section(
        [
            dmc.Title(section_title(prop), order=3, className="dlc-toc-target"),
            dmc.Group(meta, gap=6, mt=4, mb=6),
            dmc.Text(section_copy(family, prop), c="dimmed", size="sm", maw=640),
        ],
        id=f"section-{prop}",
        className="dlc-prop-doc",
    )


def build_pager(family: str, name: str) -> dmc.SimpleGrid:
    i = CATALOG.index((family, name))
    cells = []
    for label, j, align in (("Previous", i - 1, "left"), ("Next", i + 1, "right")):
        if 0 <= j < len(CATALOG):
            f, n = CATALOG[j]
            cells.append(dmc.Anchor(
                dmc.Paper([dmc.Text(label, size="xs", c="dimmed"), dmc.Text(n, fw=600)],
                          withBorder=True, p="md", ta=align, className="dlc-pager-card"),
                href=detail_path(f, n), underline="never",
            ))
        else:
            cells.append(html.Div())
    return dmc.SimpleGrid(cells, cols=2, mt="xl")


def build_detail(family: str, name: str) -> html.Div:
    upstream = FAMILY_LOOKUP[family][0]
    credit = CREDITS_BY_FAMILY[family]
    props = configurable_props(family, name, COMPONENT_LOOKUP[(family, name)])
    values = default_values(family, name, props)
    sent = sent_values(family, name, values)

    # agent_orbs reads best in its own order: what the orb is (variant, shape,
    # render) before how dense and tilted it is.
    order = FAMILY_PROP_ORDER[family] if family == "agent_orbs" else WORKBENCH_PROP_PRIORITY
    wb_props = [p for p in order if p in props]
    wb_props += [p for p in props if p not in wb_props]
    controls = [workbench_control(p, values.get(p), family, props, name) for p in wb_props]

    demo = dmc.Paper(
        [
            html.Div(
                [
                    html.Div(instantiate(family, name, sent), id="detail-preview",
                             className="dlc-preview-panel"),
                    html.Div(
                        [
                            dmc.Group(
                                [dmc.Text("Controls", size="xs", fw=700, tt="uppercase", c="dimmed"),
                                 dmc.Button("Reset", id="detail-reset", n_clicks=0, variant="subtle",
                                            size="compact-xs", color="gray",
                                            leftSection=icon("reset"))],
                                justify="space-between",
                            ),
                            dmc.Stack(controls, gap="sm", id="detail-controls"),
                        ],
                        className="dlc-controls",
                    ),
                ],
                className="dlc-demo-top",
            ),
            dmc.CodeHighlight(id="detail-snippet", code=build_snippet(family, name, sent).rstrip(),
                              language="python", className="dlc-demo-code"),
        ],
        withBorder=True,
        radius="lg",
        className="dlc-demo",
    )

    content = html.Div(
        [
            dcc.Store(id="detail-meta", data={"family": family, "name": name, "props": props}),
            dmc.Breadcrumbs(
                [dmc.Anchor([icon(family), upstream], href=f"/#family-{family}", size="sm"),
                 dmc.Text(name, size="sm", **{"aria-current": "page"})],
                separator=icon("chevron"),
            ),
            dmc.Title(name, order=1, mt="xs"),
            dmc.Text(description_for(family, name, upstream), c="dimmed", mt=6, maw=640),
            dmc.Group(
                [
                    dmc.Code(call_signature(family, name)[0]),
                    external_link(dmc.Badge([credit["npm"], icon("external")], variant="light",
                                            color="gray", radius="sm", tt="none",
                                            className="dlc-badge-link"),
                                  credit["homepage"]),
                    dmc.Badge(credit["spdx"], variant="outline", color="gray", radius="sm"),
                ],
                gap="xs",
                mt="sm",
            ),
            dmc.Title("Demo", order=2, className="dlc-toc-target dlc-section-title", id="section-preview"),
            demo,
            dmc.Title("Props", order=2, className="dlc-toc-target dlc-section-title"),
            *[build_prop_doc_section(family, p, values.get(p)) for p in props],
            build_pager(family, name),
            build_footer(),
        ],
        className="dlc-detail-content",
    )
    toc = html.Aside(
        [
            dmc.Text("On this page", size="xs", fw=700, tt="uppercase", c="dimmed", mb="xs"),
            dmc.TableOfContents(
                id="detail-toc",
                selector=".dlc-toc-target",
                size="sm",
                variant="light",
                radius="sm",
                minDepthToOffset=2,
                depthOffset=16,
                offset=HEADER_HEIGHT + 16,
                scrollIntoViewOptions={"behavior": "smooth", "block": "start"},
            ),
        ],
        className="dlc-toc",
        **{"aria-label": "On this page"},
    )
    return html.Div([content, toc], className="dlc-page dlc-detail-page")


# ---------------------------------------------------------------------------
# dlc.ascii_reveal: the loading wrapper's page
# ---------------------------------------------------------------------------

# Long enough to watch the content scramble out, shimmer and decode back.
REVEAL_DEMO_SECONDS = 1.2
_WRAPPER_METADATA = json.loads((Path(dlc.__file__).parent / "metadata.json").read_text())


def ascii_reveal_snippet(preset: str = "decode", duration: str = "fast", mascot: Optional[str] = None) -> str:
    """The Reveal the demo is showing, with only the props that left their default."""
    args = {"preset": (preset, "decode"), "duration": (duration, "fast"), "mascot": (mascot, None)}
    extra = "".join(f", {k}={format_py_value(v)}" for k, (v, default) in args.items() if v != default)
    return format_python_snippet(
        "import dash_loading_components as dlc\nfrom dash import html\n\n"
        'dlc.ascii_reveal.Reveal(html.Div(dlc.ascii_reveal.Skeleton(lines=3), id="report")'
        f"{extra})\n"
    )


def skeleton_snippet() -> str:
    return format_python_snippet(
        "import dash_loading_components as dlc\n\n"
        'dlc.ascii_reveal.Skeleton(variant="braille", lines=3)\n'
        "dlc.ascii_reveal.Skeleton(rows=4, width=64, height=64, circle=True)\n"
        'dlc.ascii_reveal.Skeleton(lines=2, animate=False, color="#f97316")\n'
    )


def _reveal_card_skeleton() -> list:
    return [
        dlc.ascii_reveal.Skeleton(rows=11, width="100%", className="dlc-ar-cover"),
        dlc.ascii_reveal.Skeleton(lines=1, widths=["45%"], seed=2, className="dlc-ar-title"),
        dlc.ascii_reveal.Skeleton(lines=3, seed=3, className="dlc-ar-blurb"),
        dlc.ascii_reveal.Skeleton(lines=2, widths=["100%"], seed=4, className="dlc-ar-stats"),
    ]


def _reveal_card_content(n: int) -> list:
    """One family's summary; each load shows the next, so there is new data to decode."""
    key, label, items = FAMILIES[n % len(FAMILIES)]
    credit = CREDITS_BY_FAMILY[key]
    stats = (("Components", str(len(items))), ("Version", credit["version"]), ("License", credit["spdx"]))
    return [
        html.Img(src="/assets/og-card.png", alt="", className="dlc-ar-cover"),
        html.H3(label, className="dlc-ar-title"),
        html.P(credit["blurb"], className="dlc-ar-blurb"),
        html.Dl([html.Div([html.Dt(k), html.Dd(v)]) for k, v in stats], className="dlc-ar-stats"),
        html.A("Browse the family", href=f"/#family-{key}", className="dlc-ar-button",
               **{"data-ascii": "fade"}),
    ]


def _labelled(label: str, control) -> dmc.Stack:
    return dmc.Stack([dmc.Text(label, size="sm", fw=500), control], gap=4)


def _wrapper_prop_docs(component: str, skip: frozenset = frozenset({"id"})) -> list[html.Section]:
    """One section per prop, in the words of the component's own propTypes."""
    props = _WRAPPER_METADATA[f"src/lib/components/ascii_reveal/AsciiReveal{component}.react.js"]["props"]
    return [
        html.Section(
            [
                dmc.Title(prop, order=3, className="dlc-toc-target"),
                dmc.Text(" ".join(meta["description"].replace("`", "").split()), c="dimmed", size="sm",
                         maw=640, mt=4),
            ],
            id=f"section-{component.lower()}-{prop}",
            className="dlc-prop-doc",
        )
        for prop, meta in props.items() if prop not in skip
    ]


def _wrapper_table(head: tuple[str, str], rows: list[tuple[str, str]]) -> dmc.Table:
    return dmc.Table(
        [dmc.TableThead(dmc.TableTr([dmc.TableTh(h) for h in head])),
         dmc.TableTbody([dmc.TableTr([dmc.TableTd(dmc.Code(k)), dmc.TableTd(dmc.Text(v, size="sm"))])
                         for k, v in rows])],
        verticalSpacing="xs", className="dlc-ar-table",
    )


def _wrapper_heading(credit: dict, order: int) -> dmc.Group:
    return dmc.Group(
        [
            dmc.Title([icon("ascii_reveal"), "ascii-reveal"], order=order, className="dlc-family-title"),
            dmc.Code("dlc.ascii_reveal"),
            external_link([credit["npm"], icon("external")], credit["homepage"],
                          size="sm", c="dimmed", className="dlc-family-link"),
        ],
        gap="sm", align="center",
    )


def build_wrapper_teaser() -> html.Section:
    """The overview's pointer to the wrapper page, after the spinner families."""
    credit = CREDITS_BY_FAMILY["ascii_reveal"]
    return html.Section(
        [
            _wrapper_heading(credit, 2),
            dmc.Text(credit["blurb"], c="dimmed", size="sm", mt=6, mb="md"),
            dmc.Anchor(dmc.Button("See it load", variant="light"), href=WRAPPER_PATH),
        ],
        id="family-ascii_reveal",
        className="dlc-family",
    )


def build_wrapper_page() -> html.Div:
    credit = CREDITS_BY_FAMILY["ascii_reveal"]
    demo = dmc.Paper(
        [
            html.Div(
                [
                    html.Div(
                        dlc.ascii_reveal.Reveal(
                            # Not a data-ascii surface: the card stays put, so the shimmer
                            # runs only where its text and image were.
                            html.Div(_reveal_card_skeleton(), id="ar-card", className="dlc-ar-card"),
                            id="ar-reveal", className="dlc-ar-stage",
                        ),
                        className="dlc-preview-panel",
                    ),
                    html.Div(
                        [
                            dmc.Text("Controls", size="xs", fw=700, tt="uppercase", c="dimmed"),
                            dmc.Stack(
                                [
                                    _labelled("Preset", dcc.Dropdown(
                                        id="ar-preset", options=dlc.ascii_reveal.PRESETS, value="decode",
                                        clearable=False, searchable=False, className="dlc-ctrl-dropdown")),
                                    _labelled("Duration", dmc.SegmentedControl(
                                        id="ar-duration", data=["fast", "cinematic"], value="fast",
                                        fullWidth=True, size="xs")),
                                    _labelled("Mascot", dcc.Dropdown(
                                        id="ar-mascot", options=dlc.ascii_reveal.MASCOTS, value=None,
                                        searchable=False, placeholder="None (shimmer)",
                                        className="dlc-ctrl-dropdown")),
                                    dmc.Button("Load again", id="ar-load", n_clicks=0, variant="light",
                                               leftSection=icon("reset")),
                                ],
                                gap="sm",
                            ),
                        ],
                        className="dlc-controls",
                    ),
                ],
                className="dlc-demo-top",
            ),
            dmc.CodeHighlight(id="ar-snippet", code=ascii_reveal_snippet().rstrip(), language="python",
                              className="dlc-demo-code"),
        ],
        withBorder=True,
        radius="lg",
        className="dlc-demo",
    )
    skeletons = html.Div(
        [
            dmc.Paper(
                [dlc.ascii_reveal.Skeleton(variant=variant, lines=3),
                 dmc.Text(variant, size="xs", c="dimmed", mt="sm")],
                withBorder=True, radius="md", p="md", className="dlc-ar-skeleton",
            )
            for variant in dlc.ascii_reveal.SKELETON_VARIANTS
        ]
        + [
            dmc.Paper(
                [dmc.Group([dlc.ascii_reveal.Skeleton(rows=4, width=56, height=56, circle=True),
                            dlc.ascii_reveal.Skeleton(lines=2, style={"flex": 1})],
                           wrap="nowrap", gap="sm"),
                 dmc.Text("rows, circle", size="xs", c="dimmed", mt="sm")],
                withBorder=True, radius="md", p="md", className="dlc-ar-skeleton",
            ),
            dmc.Paper(
                [dlc.ascii_reveal.Skeleton(lines=3, animate=False, color=DEFAULT_COLOR),
                 dmc.Text("animate=False, color", size="xs", c="dimmed", mt="sm")],
                withBorder=True, radius="md", p="md", className="dlc-ar-skeleton",
            ),
        ],
        className="dlc-ar-skeletons",
    )
    content = html.Div(
        [
            dmc.Breadcrumbs(
                [dmc.Anchor([icon("ascii_reveal"), "ascii-reveal"], href="/#family-ascii_reveal", size="sm"),
                 dmc.Text("Reveal", size="sm", **{"aria-current": "page"})],
                separator=icon("chevron"),
            ),
            dmc.Title("Reveal", order=1, mt="xs"),
            dmc.Text(
                "A loading wrapper, not a spinner. Wrap part of a layout, and while a callback is "
                "updating anything inside it the text and images scramble into ASCII glyphs, then "
                "decode back into place around the new data. It goes where dcc.Loading would: no "
                "loading prop to wire, though setting one takes over. A chain of callbacks, or a "
                "background callback, is still one scramble and one decode.",
                c="dimmed", mt=6, maw=640,
            ),
            dmc.Group(
                [
                    dmc.Code("dlc.ascii_reveal.Reveal"),
                    external_link(dmc.Badge([credit["npm"], icon("external")], variant="light",
                                            color="gray", radius="sm", tt="none",
                                            className="dlc-badge-link"),
                                  credit["homepage"]),
                    dmc.Badge(credit["spdx"], variant="outline", color="gray", radius="sm"),
                ],
                gap="xs",
                mt="sm",
            ),
            dmc.Title("Demo", order=2, className="dlc-toc-target dlc-section-title", id="section-preview"),
            demo,
            dmc.Text(
                f"The card is filled by a callback that takes {REVEAL_DEMO_SECONDS:g} seconds. Nothing "
                "tells the wrapper it is loading: it reads that from Dash.",
                c="dimmed", size="sm", mt="sm", maw=640,
            ),
            dmc.Title("Marking children", order=2, className="dlc-toc-target dlc-section-title"),
            dmc.Text(
                "Text, images, canvases and videos take part on their own. A data-ascii attribute "
                'on a child changes how: html.Div(..., **{"data-ascii": "surface"}).',
                c="dimmed", size="sm", maw=640, mb="sm",
            ),
            _wrapper_table(("data-ascii", "Effect"), [
                ("surface", "Cards and panels: a dot field and corner frame first, then the surface fades in. "
                            "For cards that hold still: on one whose own content reloads, the shimmer is "
                            "drawn for the card and again for everything in it, overlapping."),
                ("fade", "Buttons, chips and badges: fade in on the wave."),
                ("media", "Draw any element as a glyph texture, the way images are."),
                ("skip", "Leave this subtree alone, such as a toolbar that must stay usable."),
            ]),
            dmc.Title("Theming", order=2, className="dlc-toc-target dlc-section-title"),
            dmc.Text(
                "Colors and font are CSS custom properties read from the wrapper, so they go in "
                'style: dlc.ascii_reveal.Reveal(..., style={"--ascii-accent": "#f97316"}).',
                c="dimmed", size="sm", maw=640, mb="sm",
            ),
            _wrapper_table(("Property", "Sets"), [
                ("--ascii-accent", "The cursor, the blueprint glyphs and the terminal skeleton."),
                ("--ascii-glyph", "Scramble glyphs. Default: the text's own color at half strength."),
                ("--ascii-flash", "A brief color as each character lands."),
                ("--ascii-mascot", "The line-art mascots."),
                ("--ascii-skeleton", "Skeleton glyphs. Default: the text color."),
                ("--ascii-font", "The glyph font. Default: the system monospace."),
                ("--ascii-surface", "The color behind transparent images, when detection is wrong."),
            ]),
            dmc.Title("Reveal props", order=2, className="dlc-toc-target dlc-section-title"),
            *_wrapper_prop_docs("Reveal"),
            dmc.Title("Skeleton", order=2, className="dlc-toc-target dlc-section-title",
                      id="section-skeleton"),
            dmc.Text(
                "A placeholder in the same glyphs, for content that has not arrived: lines for a "
                "paragraph, rows for an image or an avatar. On its own it is a drop-in for a gray "
                "skeleton. Inside a Reveal it is left alone while loading, and whatever replaces it "
                "decodes in.",
                c="dimmed", maw=640, mb="md",
            ),
            skeletons,
            dmc.CodeHighlight(code=skeleton_snippet().rstrip(), language="python", mt="md",
                              className="dlc-ar-code"),
            dmc.Title("Skeleton props", order=2, className="dlc-toc-target dlc-section-title"),
            *_wrapper_prop_docs("Skeleton"),
            build_footer(),
        ],
        className="dlc-detail-content",
    )
    toc = html.Aside(
        [
            dmc.Text("On this page", size="xs", fw=700, tt="uppercase", c="dimmed", mb="xs"),
            dmc.TableOfContents(
                id="detail-toc",
                selector=".dlc-toc-target",
                size="sm",
                variant="light",
                radius="sm",
                minDepthToOffset=2,
                depthOffset=16,
                offset=HEADER_HEIGHT + 16,
                scrollIntoViewOptions={"behavior": "smooth", "block": "start"},
            ),
        ],
        className="dlc-toc",
        **{"aria-label": "On this page"},
    )
    return html.Div([content, toc], className="dlc-page dlc-detail-page")


@callback(
    Output("ar-card", "children"),
    Input("ar-load", "n_clicks"),
    Input("ar-preset", "value"),
    Input("ar-duration", "value"),
    Input("ar-mascot", "value"),
)
def load_reveal_demo(n_clicks, _preset, _duration, _mascot):
    """The slow callback the demo wraps. Every control replays it."""
    time.sleep(REVEAL_DEMO_SECONDS)
    return _reveal_card_content(n_clicks or 0)


@callback(
    Output("ar-reveal", "preset"),
    Output("ar-reveal", "duration"),
    Output("ar-reveal", "mascot"),
    Output("ar-snippet", "code"),
    Input("ar-preset", "value"),
    Input("ar-duration", "value"),
    Input("ar-mascot", "value"),
    prevent_initial_call=True,
)
def update_reveal_demo(preset, duration, mascot):
    return preset, duration, mascot, ascii_reveal_snippet(preset, duration, mascot).rstrip()


def _credits_badge(spdx: str) -> dmc.Badge:
    color = "teal" if spdx == "MIT" else "orange" if spdx.startswith("Apache") else "yellow"
    return dmc.Badge(spdx, variant="light", color=color, radius="sm")


def _credits_links(entry: dict) -> list:
    links = [external_link("npm", f"https://www.npmjs.com/package/{entry['npm']}", size="sm")]
    if entry.get("homepage") and "npmjs.com" not in entry["homepage"]:
        links += [" · ", external_link("homepage", entry["homepage"], size="sm")]
    if entry.get("repo"):
        links += [" · ", external_link("repo", entry["repo"], size="sm")]
    return links


def build_credits() -> html.Div:
    rows = [
        dmc.TableTr([
            dmc.TableTd([dmc.Code(f"dlc.{e['family']}"),
                         *([dmc.Badge("gated", variant="light", color="yellow", radius="sm", ml=6)]
                           if e["status"] == "gated" else [])]),
            dmc.TableTd([dmc.Code(e["npm"]), dmc.Text(f" {e['version']}", span=True, size="sm", c="dimmed")]),
            dmc.TableTd(_credits_badge(e["spdx"])),
            dmc.TableTd(_credits_links(e)),
            dmc.TableTd(dmc.Text(e["blurb"], size="sm")),
        ])
        for e in UPSTREAM_CREDITS
    ]
    table = dmc.TableScrollContainer(
        dmc.Table(
            [dmc.TableThead(dmc.TableTr([dmc.TableTh(h) for h in
                                         ("Namespace", "Upstream package", "License", "Links", "Notes")])),
             dmc.TableTbody(rows)],
            verticalSpacing="sm",
            highlightOnHover=True,
            className="dlc-credits-table",
        ),
        minWidth=720,
    )
    return html.Div(
        [
            dmc.Title("Credits & Licenses", order=1),
            dmc.Text(
                [
                    dmc.Text("dash-loading-components", span=True, fw=600, c="var(--mantine-color-text)"),
                    " is licensed under the ",
                    external_link("MIT License", f"{REPO_URL}/blob/main/LICENSE"),
                    " and wraps third-party React loading-indicator libraries, redistributed "
                    "under their own licenses. The full inventory lives in ",
                    external_link("docs/UPSTREAM-INVENTORY.md", f"{REPO_URL}/blob/main/docs/UPSTREAM-INVENTORY.md"),
                    " and the root ",
                    external_link("NOTICE", f"{REPO_URL}/blob/main/NOTICE"),
                    " file.",
                ],
                c="dimmed", maw=720, mt="sm", mb="xl",
            ),
            table,
            dmc.Title("Not wrapped", order=2, mt="xl", size="h3"),
            dmc.Text(
                "css-spinners (GPL-3.0) and react18-loaders (MPL-2.0) are left out: their "
                "licenses are not compatible with MIT distribution.",
                c="dimmed", maw=720, mt="xs",
            ),
            dmc.Text(["Copyright © 2026 ", external_link("Phyla Technologies", "https://github.com/PhylaTech")],
                     size="sm", c="dimmed", mt="xl"),
            build_footer(),
        ],
        className="dlc-page dlc-credits",
    )


def build_404() -> html.Div:
    return html.Div(
        [
            dmc.Title("Not found", order=1),
            dmc.Text("There is no page at this address.", c="dimmed", mt="sm", mb="lg"),
            dmc.Anchor(dmc.Button("Back to the overview", variant="light"), href="/"),
            build_footer(),
        ],
        className="dlc-page",
    )


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

# Link previews are cached per URL by Slack, X and the rest, so a new card
# only shows once the URL changes: version it by the file's own bytes.
_OG_IMAGE = f"{SITE_URL}/assets/og-card.png?v=" + hashlib.md5(
    (Path(__file__).parent / "assets" / "og-card.png").read_bytes()
).hexdigest()[:8]
_PUBLISHED = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
_OG_DESCRIPTION = (
    "One Dash install for loaders across multiple React families — "
    "gallery, common API, and namespaces."
)

app = Dash(
    __name__,
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
        {"name": "description", "content": _OG_DESCRIPTION},
        # LinkedIn's inspector wants an author and a publish date. Each
        # deploy republishes the site, so the date is when this process began.
        {"name": "author", "content": "Phyla Technologies"},
        {"property": "article:author", "content": "https://github.com/PhylaTech"},
        {"property": "article:published_time", "content": _PUBLISHED},
        {"property": "og:updated_time", "content": _PUBLISHED},
        {"property": "og:title", "content": "dash-loading-components"},
        {"property": "og:description", "content": _OG_DESCRIPTION},
        {"property": "og:type", "content": "website"},
        {"property": "og:url", "content": f"{SITE_URL}/"},
        {"property": "og:site_name", "content": "PhylaTech"},
        {"property": "og:image", "content": _OG_IMAGE},
        {"property": "og:image:width", "content": "1200"},
        {"property": "og:image:height", "content": "630"},
        {"property": "og:image:alt", "content": "dash-loading-components: multi-family loading indicator gallery for Dash"},
        {"name": "twitter:card", "content": "summary_large_image"},
        {"name": "twitter:title", "content": "dash-loading-components"},
        {"name": "twitter:description", "content": _OG_DESCRIPTION},
        {"name": "twitter:image", "content": _OG_IMAGE},
    ],
)
app.title = "dash-loading-components · gallery"
# WSGI entry point: `gunicorn gallery:server`
server = app.server

# The bundles, the layout and every callback payload are text that gzips to a
# fifth of its size, and gunicorn does not compress.
from flask_compress import Compress  # noqa: E402

Compress(server)


@server.after_request
def _cache_headers(response):
    """Dash names its component bundles by version and mtime (and the gallery's
    own assets are cache-busted with ?m=), so a year-long cache is safe."""
    path = request.path
    if path.startswith(("/_dash-component-suites/", "/assets/")) and response.status_code == 200:
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    return response


@server.route("/robots.txt")
def _robots():
    return Response("User-agent: *\nAllow: /\n", mimetype="text/plain")


# Apply the saved color scheme before first paint, so a dark-mode visitor
# never sees a white flash while the bundle loads. Mantine takes over after,
# reading and writing the same localStorage key.
_COLOR_SCHEME_BOOTSTRAP = (
    "<script>try{var s=localStorage.getItem('mantine-color-scheme-value');"
    "if(!s||s==='auto')s=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';"
    "document.documentElement.setAttribute('data-mantine-color-scheme',s)}catch(e){}"
    # The search hint names the modifier this platform uses (⌘ or Ctrl).
    "if(/Mac|iPhone|iPad/.test(navigator.platform))document.documentElement.dataset.mac=''</script>"
)
app.index_string = app.index_string.replace("<html>", '<html lang="en">', 1).replace(
    "<head>", "<head>" + _COLOR_SCHEME_BOOTSTRAP, 1)
# Our mark instead of Dash's default favicon: the SVG, with the ICO first
# for clients that ignore SVG icons (browsers take the last suitable link),
# and a 180px PNG for phone home screens. scripts/og_card.py renders the ICO
# and the PNG from the SVG.
app.index_string = app.index_string.replace(
    "{%favicon%}",
    '<link rel="icon" href="/assets/favicon.ico" sizes="any">'
    '<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">'
    '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">',
    1,
)

app.layout = dmc.MantineProvider(
    [
        dcc.Location(id="url", refresh=False),
        dmc.AppShell(
            [
                build_header(),
                build_navbar(),
                dmc.AppShellMain(html.Div(id="page")),
            ],
            id="appshell",
            header={"height": HEADER_HEIGHT},
            navbar={"width": NAVBAR_WIDTH, "breakpoint": "sm", "collapsed": {"mobile": True}},
            padding=0,
        ),
    ],
    theme=THEME,
    defaultColorScheme="auto",
)


@callback(Output("page", "children"), Input("url", "pathname"))
def render_page(pathname):
    mode, family, name = parse_pathname(pathname)
    if mode == "overview":
        return build_overview()
    if mode == "detail":
        return build_detail(family, name)
    if mode == "wrapper":
        return build_wrapper_page()
    if mode == "credits":
        return build_credits()
    return build_404()


# The mobile navbar opens from the burger and closes on navigation. Both run
# in the browser: a server round trip here reads as a sticky drawer.
clientside_callback(
    """(opened, navbar) => ({...navbar, collapsed: {mobile: !opened}})""",
    Output("appshell", "navbar"),
    Input("nav-burger", "opened"),
    State("appshell", "navbar"),
)
clientside_callback(
    """() => false""",
    Output("nav-burger", "opened"),
    Input("url", "pathname"),
    prevent_initial_call=True,
)


def _coerce_control_value(prop: str, raw: Any, family: str, name: str) -> Any:
    spec = prop_spec(family, prop, name)
    if family == "indicators" and prop == "size":
        return raw
    if prop == "size":
        if raw in (None, ""):
            return SIZE_PRESET_DEFAULT
        return min(max(int(float(raw)), SIZE_MIN), SIZE_MAX)
    if spec and spec["kind"] == "bool":
        return bool(raw)
    if spec and spec["kind"] == "slider":
        if raw is None:
            return spec["default"]
        return int(raw) if float(spec["step"]).is_integer() else float(raw)
    if spec and spec["kind"] in ("text", "color"):
        return (raw or "").strip()
    if spec and spec["kind"] == "enum":
        return next((o for o in spec["options"] if str(o) == str(raw)), spec["default"])
    return raw


def _control_values(family: str, name: str, props: list[str]) -> tuple[dict, dict]:
    """Page defaults split into (value controls, switches), in control form."""
    defaults = default_values(family, name, props)
    values, switches = {}, {}
    for prop, v in defaults.items():
        spec = prop_spec(family, prop, name)
        if spec and spec["kind"] == "bool" and not (family == "indicators" and prop == "size"):
            switches[prop] = bool(v)
        elif prop == "size" and uses_size_presets(family, props):
            values[prop] = int(v)
        elif spec and spec["kind"] in ("text", "color"):
            values[prop] = v or ""
        elif spec and spec["kind"] == "enum":
            values[prop] = str(v)
        else:
            values[prop] = v
    return values, switches


@callback(
    Output({"type": "prop-ctrl", "prop": ALL, "kind": ALL}, "value"),
    Output({"type": "prop-switch", "prop": ALL}, "checked"),
    Input("detail-reset", "n_clicks"),
    State({"type": "prop-ctrl", "prop": ALL, "kind": ALL}, "id"),
    State({"type": "prop-switch", "prop": ALL}, "id"),
    State("detail-meta", "data"),
    prevent_initial_call=True,
)
def reset_detail_controls(n_clicks, value_ids, switch_ids, meta):
    """Put every control back where the page started."""
    if not n_clicks or not meta:
        return no_update, no_update
    values, switches = _control_values(meta["family"], meta["name"], meta["props"])
    return ([values.get(i["prop"]) for i in value_ids],
            [switches.get(i["prop"], False) for i in switch_ids])


@callback(
    Output("detail-preview", "children"),
    Output("detail-snippet", "code"),
    Input({"type": "prop-ctrl", "prop": ALL, "kind": ALL}, "value"),
    Input({"type": "prop-switch", "prop": ALL}, "checked"),
    State({"type": "prop-ctrl", "prop": ALL, "kind": ALL}, "id"),
    State({"type": "prop-switch", "prop": ALL}, "id"),
    State("detail-meta", "data"),
    prevent_initial_call=True,
)
def update_detail(raw_values, raw_checked, value_ids, switch_ids, meta):
    if not meta:
        return no_update, no_update
    family, name = meta["family"], meta["name"]
    collected = {
        i["prop"]: _coerce_control_value(i["prop"], raw, family, name)
        for raw, i in [*zip(raw_values, value_ids), *zip(raw_checked, switch_ids)]
    }
    # Snippet order follows the page's prop order, not the control order.
    values = {p: collected[p] for p in meta["props"] if p in collected}
    sent = sent_values(family, name, values)
    return instantiate(family, name, sent), build_snippet(family, name, sent).rstrip()


# Color field, native picker and swatch stay in step, in the browser.
clientside_callback(
    ClientsideFunction(namespace="dlc", function_name="syncColor"),
    Output({"type": "prop-ctrl", "prop": MATCH, "kind": "color"}, "value", allow_duplicate=True),
    Output({"type": "color-swatch", "prop": MATCH}, "value"),
    Output({"type": "color-chip", "prop": MATCH}, "style"),
    Input({"type": "color-swatch", "prop": MATCH}, "value"),
    Input({"type": "prop-ctrl", "prop": MATCH, "kind": "color"}, "value"),
    prevent_initial_call=True,
)

# Size presets and the custom px field stay in step, in the browser: a preset
# writes its size into the field, and the field lights a preset only while it
# holds exactly that size.
clientside_callback(
    """(preset, typed) => {
        const {no_update, callback_context} = window.dash_clientside;
        const fromPreset = callback_context.triggered[0].prop_id.includes('size-preset');
        if (fromPreset) return [preset ? Number(preset) : no_update, no_update];
        const match = %s.includes(typed) ? String(typed) : null;
        return [no_update, match];
    }""" % json.dumps(sorted(SIZE_PRESET_VALUES)),
    Output({"type": "prop-ctrl", "prop": MATCH, "kind": "size"}, "value", allow_duplicate=True),
    Output({"type": "size-preset", "prop": MATCH}, "value"),
    Input({"type": "size-preset", "prop": MATCH}, "value"),
    Input({"type": "prop-ctrl", "prop": MATCH, "kind": "size"}, "value"),
    prevent_initial_call=True,
)

# Slider readouts follow the thumb without a server round trip, formatted as
# the server's f"{v:g}" first renders them (0.1 steps arrive as 1.2000000002).
clientside_callback(
    """(v) => String(+Number(v).toFixed(4))""",
    Output({"type": "prop-readout", "prop": MATCH}, "children"),
    Input({"type": "prop-ctrl", "prop": MATCH, "kind": "slider"}, "value"),
    prevent_initial_call=True,
)


if __name__ == "__main__":
    _port = int(os.environ.get("PORT", "8050"))
    print("dlc gallery: http://127.0.0.1:%d/  (REACT_VERSION=%s)" % (_port, os.environ.get("REACT_VERSION")))
    app.run(host="0.0.0.0", port=_port, debug=False)
