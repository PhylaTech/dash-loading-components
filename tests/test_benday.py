"""Tests for the benday family wrap (vendored source, no npm package).

Checks: prop passthrough, the registry holding exactly the 21 presets, and in a
real browser that the production bundle bakes the image and paints the canvas
(the vendored TypeScript must survive webpack), that `currentColor` follows the
page, that a pre-baked `dot_map` is drawn without `src`, and that `playing=False`
freezes the frame.
"""
from __future__ import annotations

import dash
from dash import Dash, html

import dash_loading_components as dlc

dash._dash_renderer._set_react_version("19.2.4")
from dash_loading_components import benday
from dash_loading_components.registry import COMPONENT_LOOKUP, list_libraries, list_spinners

PRESETS = [
    "contour", "shimmer", "ripple", "breathe", "scan", "cascade", "weave",
    "rain", "swirl", "orbit", "comet", "radar", "pinwheel", "beacon",
    "flicker", "wave", "equalizer", "resolve", "scatter", "magnetic", "glitch",
]

OPTIONS = {
    "src": "/assets/logo.svg", "preset": "orbit", "state": "done", "size": 96,
    "fit": "natural", "color": "#123456", "dot_scale": 0.8, "shape": "diamond",
    "glow": 0.3, "padding": 0.1, "weight": 0.7, "reduced_motion": True,
    "aria_label": "Loading", "bake": {"grid": 16}, "rate": 2.0, "playing": False,
}


class TestProps:
    def test_all_options_recorded(self):
        node = dlc.benday.Logo(**OPTIONS).to_plotly_json()["props"]
        for prop, value in OPTIONS.items():
            assert node[prop] == value, prop

    def test_available_properties_cover_the_api(self):
        assert not set(OPTIONS) - set(dlc.benday.Logo().available_properties)
        assert "dot_map" in dlc.benday.Logo().available_properties


class TestRegistry:
    def test_exactly_the_21_presets(self):
        assert "benday" in list_libraries()
        assert list_spinners("benday") == PRESETS
        assert list(benday.PRESETS) == PRESETS

    def test_registry_builds_the_preset_with_the_demo_image(self):
        node = COMPONENT_LOOKUP[("benday", "comet")](size=48).to_plotly_json()["props"]
        assert node == {"src": benday.DEMO_SRC, "preset": "comet", "size": 48}

    def test_a_given_src_replaces_the_demo(self):
        node = COMPONENT_LOOKUP[("benday", "comet")](src="/a.png").to_plotly_json()["props"]
        assert node["src"] == "/a.png"


PROBE = """
const out = {};
document.querySelectorAll('[data-probe]').forEach((root) => {
    const c = root.querySelector('canvas');
    if (!c) { out[root.dataset.probe] = {canvas: false}; return; }
    const data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    let ink = 0, red = 0;
    for (let i = 0; i < data.length; i += 4) {
        if (data[i + 3] < 128) continue;
        ink++;
        if (data[i] > 150 && data[i + 1] < 90 && data[i + 2] < 90) red++;
    }
    const r = c.getBoundingClientRect();
    out[root.dataset.probe] = {canvas: true, ink, red, w: r.width, h: r.height, label: c.getAttribute('aria-label'),
                               png: c.toDataURL()};
});
return out;
"""


def _console_errors(dash_duo):
    """Browser errors, minus the ones a gallery import leaves on the first app of a
    process: gallery's callbacks are global, so that app gets them without its layout."""
    return [log for log in dash_duo.get_logs() if "ID not found in layout" not in log["message"]
            and "dash_renderer" not in log["message"]]


def _start(dash_duo, probes, wait_ms=1500):
    app = Dash(__name__)
    app.layout = html.Div([html.Div(node, **{"data-probe": key}) for key, node in probes])
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe] canvas")
    dash_duo.driver.execute_script(f"return new Promise((r) => setTimeout(r, {wait_ms}));")


def test_every_preset_paints_a_canvas(dash_duo):
    """The image is baked in the browser and drawn: no blank canvas, no console error."""
    _start(dash_duo, [(p, COMPONENT_LOOKUP[("benday", p)](size=64)) for p in PRESETS])
    found = dash_duo.driver.execute_script(PROBE)
    for preset in PRESETS:
        assert found[preset]["canvas"], preset
        assert found[preset]["ink"] > 0, f"{preset}: blank canvas"
        assert (found[preset]["w"], found[preset]["h"]) == (64, 64)
    assert found["orbit"]["label"] == "Thinking…"
    assert _console_errors(dash_duo) == []


def test_idle_and_done_settle_to_the_crisp_mark(dash_duo):
    _start(dash_duo, [(s, dlc.benday.Logo(src=benday.DEMO_SRC, state=s)) for s in ("idle", "done")])
    found = dash_duo.driver.execute_script(PROBE)
    assert found["idle"]["ink"] > 0 and found["done"]["ink"] > 0
    assert found["idle"]["label"] == "Idle" and found["done"]["label"] == "Done"


def test_current_color_follows_the_page_and_color_overrides(dash_duo):
    _start(dash_duo, [
        ("inherit", html.Div(dlc.benday.Logo(src=benday.DEMO_SRC, state="done"), style={"color": "rgb(220, 30, 30)"})),
        ("pinned", html.Div(dlc.benday.Logo(src=benday.DEMO_SRC, state="done", color="rgb(0, 0, 200)"),
                            style={"color": "rgb(220, 30, 30)"})),
    ])
    found = dash_duo.driver.execute_script(PROBE)
    assert found["inherit"]["red"] > 0
    assert found["pinned"]["red"] == 0 and found["pinned"]["ink"] > 0


def test_dot_map_is_drawn_without_src(dash_duo):
    dots = [{"col": c, "row": r, "x": (c + 0.5) / 4, "y": (r + 0.5) / 4, "v": 1, "t": 1, "d": 1}
            for c in range(4) for r in range(4)]
    dot_map = {"cols": 4, "rows": 4, "aspect": 1, "dots": dots, "cells": 16, "maskMode": "alpha"}
    _start(dash_duo, [("m", dlc.benday.Logo(dot_map=dot_map, state="done"))])
    assert dash_duo.driver.execute_script(PROBE)["m"]["ink"] > 0


def test_playing_false_freezes_the_frame(dash_duo):
    _start(dash_duo, [
        ("playing", dlc.benday.Logo(src=benday.DEMO_SRC, preset="orbit")),
        ("paused", dlc.benday.Logo(src=benday.DEMO_SRC, preset="orbit", playing=False)),
    ])
    first = dash_duo.driver.execute_script(PROBE)
    dash_duo.driver.execute_script("return new Promise((r) => setTimeout(r, 400));")
    second = dash_duo.driver.execute_script(PROBE)
    assert first["playing"]["png"] != second["playing"]["png"]
    assert first["paused"]["png"] == second["paused"]["png"]


def test_state_and_rate_act_on_a_running_canvas(dash_duo):
    """Thinking moves; done settles and holds. rate=0 holds a thinking canvas, the default moves it."""
    src = benday.DEMO_SRC
    _start(dash_duo, [
        ("thinking", dlc.benday.Logo(src=src, preset="orbit")),
        ("done", dlc.benday.Logo(src=src, preset="orbit", state="done")),
        ("rate0", dlc.benday.Logo(src=src, preset="orbit", rate=0)),
    ])
    first = dash_duo.driver.execute_script(PROBE)
    dash_duo.driver.execute_script("return new Promise((r) => setTimeout(r, 400));")
    second = dash_duo.driver.execute_script(PROBE)
    assert first["thinking"]["png"] != second["thinking"]["png"]
    assert first["done"]["png"] == second["done"]["png"]
    assert first["rate0"]["png"] == second["rate0"]["png"]


class TestGallery:
    def test_controls_and_snippet(self):
        import gallery
        props = gallery.configurable_props("benday", "orbit", COMPONENT_LOOKUP[("benday", "orbit")])
        assert props == ["size", "color", "rate", "playing", "state", "shape", "dot_scale", "glow",
                         "padding", "weight", "aria_label", "className"]
        sent = gallery.sent_values("benday", "orbit", gallery.default_values("benday", "orbit", props))
        assert sent == {"size": 64}
        snippet = gallery.build_snippet("benday", "orbit", sent)
        assert 'dlc.benday.Logo(src="/assets/logo.svg", preset="orbit", size=64)' in snippet

    def test_no_benday_in_the_header_brand_mark(self):
        import gallery
        assert all(("benday", p) in gallery.MARK_SKIP for p in PRESETS)
