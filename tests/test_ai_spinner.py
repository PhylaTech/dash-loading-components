"""Tests for the ai_spinner family wrap.

Checks: prop passthrough, the registry holding the 72 sets, namespace exports,
and in a real browser that every set paints (the component must survive tree
shaking, and a set that draws nothing must fail here), that `state`, `color`
and `size` are honoured, and that `start_at` picks the frozen frame.
"""
from __future__ import annotations

import dash
import pytest
from dash import Dash, html

import dash_loading_components as dlc

dash._dash_renderer._set_react_version("19.2.4")
from dash_loading_components import ai_spinner
from dash_loading_components.registry import COMPONENT_LOOKUP, list_libraries, list_spinners

OPTIONS = {
    "set": "galaxy",
    "state": "searching",
    "size": 32,
    "theme": "dark",
    "color": "#123456",
    "rate": 2.0,
    "playing": False,
    "start_at": 1.5,
    "decorative": True,
    "aria_label": "Searching",
}


class TestProps:
    def test_all_options_recorded(self):
        node = dlc.ai_spinner.Spinner(**OPTIONS).to_plotly_json()["props"]
        for prop, value in OPTIONS.items():
            assert node[prop] == value, f"{prop}: expected {value!r}, got {node.get(prop)!r}"

    def test_available_properties_cover_the_api(self):
        assert not set(OPTIONS) - set(dlc.ai_spinner.Spinner().available_properties)

    def test_defaults_unset(self):
        assert dlc.ai_spinner.Spinner().to_plotly_json()["props"] == {}


class TestRegistry:
    def test_in_libraries(self):
        assert "ai_spinner" in list_libraries()

    def test_every_set_is_a_spinner(self):
        assert list_spinners("ai_spinner") == ai_spinner.SET_NAMES
        assert len(ai_spinner.SET_NAMES) == 72 == len(set(ai_spinner.SET_NAMES))

    def test_registry_builds_the_set(self):
        node = COMPONENT_LOOKUP[("ai_spinner", "galaxy")](size=20).to_plotly_json()["props"]
        assert node == {"set": "galaxy", "size": 20}

    def test_no_flat_export_of_the_short_name(self):
        assert not hasattr(dlc, "Spinner")
        assert callable(dlc.AiSpinnerSpinner)


PROBE = """
const out = {};
document.querySelectorAll('[data-probe]').forEach((root) => {
    const c = root.querySelector('canvas');
    if (!c) { out[root.dataset.probe] = {canvas: false}; return; }
    const data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    let ink = 0, r = 0, g = 0, b = 0;
    for (let i = 0; i < data.length; i += 4) {
        if (data[i + 3] < 32) continue;
        ink++; r += data[i]; g += data[i + 1]; b += data[i + 2];
    }
    const box = c.getBoundingClientRect();
    out[root.dataset.probe] = {
        canvas: true, ink, w: box.width, h: box.height,
        rgb: ink ? [r / ink, g / ink, b / ink] : null,
        label: c.getAttribute('aria-label'), pixels: c.toDataURL(),
    };
});
return out;
"""


def _start(dash_duo, probes, wait_ms=800):
    app = Dash(__name__)
    app.layout = html.Div(
        [html.Div(node, **{"data-probe": key}) for key, node in probes],
        style={"color": "#111"},
    )
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe] canvas")
    dash_duo.driver.execute_script(f"return new Promise((r) => setTimeout(r, {wait_ms}));")
    return app


@pytest.mark.parametrize("chunk", range(0, 72, 12))
def test_every_set_paints(dash_duo, chunk):
    """No set may be blank in any state: a non-rendering set must fail here,
    not ship in the gallery. Each is drawn paused at a few times, since a
    loop can legitimately be empty at one instant (glyph/connecting at 1.4 s)."""
    times = (0.4, 1.4, 2.4, 3.4)
    probes = [
        (f"{s}/{st}@{t}", dlc.ai_spinner.Spinner(set=s, state=st, playing=False, start_at=t))
        for s in ai_spinner.SET_NAMES[chunk:chunk + 12] for st in ai_spinner.STATES for t in times
    ]
    _start(dash_duo, probes, wait_ms=1500)
    found = dash_duo.driver.execute_script(PROBE)
    painted = {}
    for key, v in found.items():
        painted[key.split("@")[0]] = painted.get(key.split("@")[0], False) or (v["canvas"] and v["ink"] > 0)
    blank = [k for k, ok in painted.items() if not ok]
    assert not blank, f"blank canvases: {blank}"


def test_states_and_sets_differ(dash_duo):
    """A set that ignored `state` (or a registry that ignored `set`) would
    draw one picture for everything."""
    probes = [
        (f"{s}/{st}", dlc.ai_spinner.Spinner(set=s, state=st, playing=False, start_at=1.4))
        for s in ("galaxy", "pulse", "bloom") for st in ("working", "composing")
    ]
    _start(dash_duo, probes)
    found = dash_duo.driver.execute_script(PROBE)
    assert len({v["pixels"] for v in found.values()}) == len(probes)


def test_color_size_and_label(dash_duo):
    _start(dash_duo, [
        ("page", dlc.ai_spinner.Spinner(set="bloom", playing=False, start_at=1.4)),
        ("red", dlc.ai_spinner.Spinner(set="bloom", playing=False, start_at=1.4, color="rgb(255, 0, 0)")),
        ("small", dlc.ai_spinner.Spinner(set="bloom", size=20, state="searching")),
        ("big", dlc.ai_spinner.Spinner(set="bloom", size=128, aria_label="Thinking hard")),
        ("hidden", dlc.ai_spinner.Spinner(set="bloom", decorative=True)),
    ])
    found = dash_duo.driver.execute_script(PROBE)
    r, g, b = found["red"]["rgb"]
    assert r > 200 and g < 40 and b < 40, found["red"]["rgb"]
    assert max(found["page"]["rgb"]) < 90, "default ink follows the page color (#111)"
    assert (found["small"]["w"], found["small"]["h"]) == (20, 20)
    assert (found["big"]["w"], found["big"]["h"]) == (128, 128)
    assert found["small"]["label"] == "Assistant is searching"
    assert found["big"]["label"] == "Thinking hard"
    assert found["hidden"]["label"] is None
    assert found["page"]["ink"] > 0 and found["small"]["ink"] > 0
    # Not asserted in the first test of a session, which collects the browser's
    # start-up noise when the whole suite is collected.
    assert dash_duo.get_logs() == []
