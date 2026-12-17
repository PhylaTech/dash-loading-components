"""Tests for the robot_heads family wrap.

Checks: prop passthrough, the registry holding exactly the nine states, the
exported shapes and states, and in a real browser that every shape and state
paints a non-blank canvas (the component must survive webpack's tree shaking),
that the head draws past its `size` box without being clipped by the wrapper,
that the colours reach the canvas, and that `playing=False` freezes the frame.
"""
from __future__ import annotations

import pytest
import dash
from dash import Dash, html

import dash_loading_components as dlc

dash._dash_renderer._set_react_version("19.2.4")
from dash_loading_components import robot_heads
from dash_loading_components.registry import list_libraries, list_spinners

STATES = [
    "idle", "thinking", "searching", "listening", "speaking",
    "working", "happy", "error", "sleeping",
]
SHAPES = ["rectangle", "square", "circle", "hexagon"]

OPTIONS = {
    "shape": "hexagon",
    "state": "thinking",
    "size": 96,
    "color": "#123456",
    "trim_color": "#654321",
    "screen_color": "#abcdef",
    "speed": 1.25,
    "paused": True,
    "interactive": False,
    "antenna": False,
    "floor_shadow": False,
    "seed": 0.4,
    "aria_label": "Thinking robot",
    "rate": 2.0,
    "playing": False,
}


class TestProps:
    def test_all_options_recorded(self):
        node = dlc.robot_heads.RobotHead(**OPTIONS).to_plotly_json()["props"]
        for prop, value in OPTIONS.items():
            assert node[prop] == value, f"{prop}: expected {value!r}, got {node.get(prop)!r}"

    def test_available_properties_cover_the_api(self):
        assert not set(OPTIONS) - set(dlc.robot_heads.RobotHead().available_properties)

    def test_defaults_unset(self):
        assert dlc.robot_heads.RobotHead().to_plotly_json()["props"] == {}

    def test_shape_and_state_are_string_enums(self):
        doc = dlc.robot_heads.RobotHead.__doc__
        for value in SHAPES + STATES:
            assert f"'{value}'" in doc, value


class TestRegistry:
    def test_in_libraries(self):
        assert "robot_heads" in list_libraries()

    def test_exactly_the_nine_states(self):
        assert list_spinners("robot_heads") == STATES
        assert robot_heads.ROBOT_HEAD_STATES == STATES
        assert robot_heads.ROBOT_HEAD_SHAPES == SHAPES

    def test_registry_builds_the_state(self):
        from dash_loading_components.registry import COMPONENT_LOOKUP
        node = COMPONENT_LOOKUP[("robot_heads", "happy")](size=96).to_plotly_json()["props"]
        assert node == {"state": "happy", "size": 96}

    def test_no_flat_export(self):
        assert not hasattr(dlc, "RobotHead")
        assert callable(dlc.RobotHeadsRobotHead)


# Ink is anything that is not fully transparent. `box` is the wrapper's layout
# box and `canvas` the canvas rect: the head reaches past the box.
PROBE = """
const out = {};
document.querySelectorAll('[data-probe]').forEach((root) => {
    const c = root.querySelector('canvas');
    if (!c) { out[root.dataset.probe] = {canvas: false}; return; }
    const data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    let ink = 0, blue = 0, red = 0;
    for (let i = 0; i < data.length; i += 4) {
        if (data[i + 3] < 128) continue;
        ink++;
        if (data[i + 2] > data[i] + 40) blue++;
        if (data[i] > data[i + 2] + 40) red++;
    }
    // The span is the size box, carrying role and label; the canvas inside it is aria-hidden.
    const span = c.parentElement;
    const r = c.getBoundingClientRect(), w = span.getBoundingClientRect();
    out[root.dataset.probe] = {
        canvas: true, ink, blue, red,
        canvasW: r.width, canvasH: r.height, boxW: w.width, boxH: w.height,
        left: r.left - w.left, top: r.top - w.top,
        label: span.getAttribute('aria-label'), role: span.getAttribute('role'),
    };
});
return out;
"""


def _start(dash_duo, probes, wait_ms=1500):
    app = Dash(__name__)
    app.layout = html.Div([html.Div(node, **{"data-probe": key}) for key, node in probes])
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe] canvas")
    dash_duo.driver.execute_script(f"return new Promise((r) => setTimeout(r, {wait_ms}));")
    return app


def test_every_shape_and_state_paints_a_canvas(dash_duo):
    """The blank-canvas guard: a bare import can be tree-shaken away, and a head
    that fails to draw must fail CI. Every shape and every state must put ink down."""
    probes = [(f"{shape}/{state}", dlc.robot_heads.RobotHead(shape=shape, state=state, size=96))
              for shape in SHAPES for state in STATES]
    _start(dash_duo, probes)
    found = dash_duo.driver.execute_script(PROBE)
    for key, _node in probes:
        info = found[key]
        assert info["canvas"], f"{key}: no canvas"
        assert info["ink"] > 500, f"{key}: blank or near-blank canvas ({info['ink']} px)"
        assert info["role"] == "img"
    assert found["rectangle/thinking"]["label"] == "Robot, thinking"
    assert dash_duo.get_logs() == []


def test_the_canvas_reaches_past_the_size_box(dash_duo):
    """Hops, antenna glow and the floor shadow draw outside `size`, so the
    wrapper must not clip them: the canvas is larger than the box and neither
    the wrapper nor the head's element hides the overflow."""
    _start(dash_duo, [("h", dlc.robot_heads.RobotHead(size=120))])
    info = dash_duo.driver.execute_script(PROBE)["h"]
    assert (info["boxW"], info["boxH"]) == (120, 120)
    assert info["canvasW"] > 120 and info["canvasH"] > 120, info
    assert info["left"] < 0 and info["top"] < 0, info
    clipped = dash_duo.driver.execute_script(
        "const r = document.querySelector('[data-probe] canvas').parentElement;"
        "return [r.parentElement, r].map((e) => getComputedStyle(e).overflow);")
    assert clipped == ["visible", "visible"], clipped


def test_colours_reach_the_canvas(dash_duo):
    """Upstream's shell is blue; `color` repaints it, `screen_color` the LEDs."""
    _start(dash_duo, [
        ("stock", dlc.robot_heads.RobotHead(state="idle", interactive=False)),
        ("red", dlc.robot_heads.RobotHead(state="idle", interactive=False, color="#c0261c")),
    ])
    found = dash_duo.driver.execute_script(PROBE)
    assert found["stock"]["blue"] > found["stock"]["red"]
    assert found["red"]["red"] > found["red"]["blue"]


SNAPSHOT = ("return Object.fromEntries([...document.querySelectorAll('[data-probe] canvas')]"
            ".map((c) => [c.closest('[data-probe]').dataset.probe, c.toDataURL()]));")


def test_playing_false_freezes_the_frame(dash_duo):
    """A playing head animates; a paused one holds its frame."""
    _start(dash_duo, [
        ("playing", dlc.robot_heads.RobotHead(state="working", interactive=False)),
        ("paused", dlc.robot_heads.RobotHead(state="working", interactive=False, playing=False)),
        ("native", dlc.robot_heads.RobotHead(state="working", interactive=False, playing=False, paused=False)),
    ])
    driver = dash_duo.driver
    first = driver.execute_script(SNAPSHOT)
    driver.execute_script("return new Promise((r) => setTimeout(r, 500));")
    second = driver.execute_script(SNAPSHOT)
    assert first["playing"] != second["playing"]
    assert first["paused"] == second["paused"]
    # An explicit native `paused` wins over `playing`.
    assert first["native"] != second["native"]


class TestGalleryControls:
    """The detail page offers only controls that act, and starts at upstream's look."""

    EXPECTED = [
        "shape", "size", "color", "trim_color", "screen_color", "rate", "playing",
        "interactive", "antenna", "floor_shadow", "seed", "aria_label", "className",
    ]

    def _page(self, name="thinking"):
        import gallery
        props = gallery.configurable_props("robot_heads", name, gallery.COMPONENT_LOOKUP[("robot_heads", name)])
        return gallery, props, gallery.default_values("robot_heads", name, props)

    def test_controls_are_the_live_props(self):
        _gallery, props, _values = self._page()
        assert props == self.EXPECTED

    def test_defaults_match_the_bare_component(self):
        gallery, _props, values = self._page()
        sent = gallery.sent_values("robot_heads", "thinking", values)
        assert sent == {"size": 160}
        snippet = gallery.build_snippet("robot_heads", "thinking", sent)
        assert 'dlc.robot_heads.RobotHead(state="thinking", size=160)' in snippet

    def test_changed_controls_reach_the_snippet(self):
        gallery, _props, values = self._page("happy")
        sent = gallery.sent_values("robot_heads", "happy", {
            **values, "shape": "circle", "color": "#16a34a", "antenna": False, "rate": 2.0,
        })
        snippet = gallery.build_snippet("robot_heads", "happy", sent)
        for part in ('shape="circle"', 'color="#16a34a"', "antenna=False", "rate=2.0"):
            assert part in snippet, snippet

    def test_every_state_has_a_blurb_and_a_route(self):
        import gallery
        for state in STATES:
            assert gallery.description_for("robot_heads", state, "robot-heads").startswith(
                f"Robot head, {state} state.")
            assert gallery.parse_pathname(f"/c/robot_heads/{state}") == ("detail", "robot_heads", state)

    def test_no_head_in_the_header_brand_mark(self):
        import gallery
        assert all(("robot_heads", s) in gallery.MARK_SKIP for s in STATES)

    def test_card_size_leaves_headroom(self):
        """The overview card clips its preview; the head is shown smaller than its page default."""
        import gallery
        assert gallery.overview_values("robot_heads", "idle")["size"] < 160


def test_gallery_detail_and_search(dash_duo):
    from dash.testing.application_runners import import_app

    dash_duo.start_server(import_app("gallery"))
    driver = dash_duo.driver
    driver.set_window_size(1440, 1200)
    driver.get(dash_duo.server_url + "/c/robot_heads/thinking")
    dash_duo.wait_for_element("#detail-preview canvas")
    dash_duo.wait_for_contains_text("#detail-snippet", "dlc.robot_heads.RobotHead")
    labels = driver.execute_script("return document.querySelector('#detail-controls').textContent")
    for title in ("Shape", "Size", "Color", "Trim color", "Screen color", "Rate", "Antenna", "Floor shadow"):
        assert title in labels, title
    # The preview panel must not clip the head's glow and hops.
    box = driver.execute_script(
        "const p = document.querySelector('#detail-preview'), c = p.querySelector('canvas').getBoundingClientRect(),"
        " r = p.getBoundingClientRect();"
        "return [c.top - r.top, r.bottom - c.bottom, c.left - r.left, r.right - c.right];")
    assert min(box) >= 0, box
    assert dash_duo.get_logs() == []
