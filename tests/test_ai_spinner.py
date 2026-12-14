"""Tests for the ai_spinner family wrap.

Checks: prop passthrough, the registry holding exactly the 72 style sets,
namespace exports, gallery controls, and in a real browser that the canvas
paints non-blank pixels, that callbacks can drive `state` live, and that
`set` and `state` reach the canvas.
"""
from __future__ import annotations

import dash
from dash import Dash, Input, Output, html

import dash_loading_components as dlc

dash._dash_renderer._set_react_version("19.2.4")
from dash_loading_components import ai_spinner
from dash_loading_components.registry import list_libraries, list_spinners

SETS = ai_spinner.SPINNER_SETS
STATES = ai_spinner.SPINNER_STATES

OPTIONS = {
    "set": "galaxy",
    "state": "searching",
    "size": 48,
    "theme": "dark",
    "speed": 1.25,
    "paused": True,
    "color": "#123456",
    "start_at": 1.5,
    "aria_label": "Searching",
    "decorative": True,
    "rate": 2.0,
    "playing": False,
}


class TestProps:
    def test_all_options_recorded(self):
        node = dlc.ai_spinner.Spinner(**OPTIONS).to_plotly_json()["props"]
        for prop, value in OPTIONS.items():
            assert node[prop] == value, f"{prop}: expected {value!r}, got {node.get(prop)!r}"

    def test_available_properties_cover_the_api(self):
        available = set(dlc.ai_spinner.Spinner().available_properties)
        assert not set(OPTIONS) - available

    def test_defaults_unset(self):
        node = dlc.ai_spinner.Spinner().to_plotly_json()["props"]
        assert node.get("set") is None or "set" not in node
        assert node.get("state") is None or "state" not in node
        assert node.get("color") is None or "color" not in node


class TestRegistry:
    def test_in_libraries(self):
        assert "ai_spinner" in list_libraries()

    def test_exactly_the_72_sets(self):
        assert list_spinners("ai_spinner") == SETS
        assert ai_spinner.SPINNER_SETS == SETS
        assert len(SETS) == 72

    def test_nine_states(self):
        assert ai_spinner.SPINNER_STATES == STATES
        assert len(STATES) == 9

    def test_registry_builds_the_set(self):
        from dash_loading_components.registry import COMPONENT_LOOKUP
        node = COMPONENT_LOOKUP[("ai_spinner", "galaxy")](size=48).to_plotly_json()["props"]
        assert node["set"] == "galaxy"
        assert node["size"] == 48

    def test_registry_lets_set_override_the_page(self):
        from dash_loading_components.registry import COMPONENT_LOOKUP
        node = COMPONENT_LOOKUP[("ai_spinner", "galaxy")](set="knot").to_plotly_json()["props"]
        assert node["set"] == "knot"

    def test_no_flat_export(self):
        assert not hasattr(dlc, "Spinner")
        assert callable(dlc.AiSpinnerSpinner)

    def test_overview_sets_are_a_subset(self):
        assert set(ai_spinner.OVERVIEW_SETS) <= set(SETS)
        assert len(ai_spinner.OVERVIEW_SETS) == 18


class TestRatePlaying:
    def test_rate_is_recorded(self):
        node = dlc.ai_spinner.Spinner(set="galaxy", rate=2.0).to_plotly_json()["props"]
        assert node["rate"] == 2.0

    def test_native_speed_wins_over_rate(self):
        node = dlc.ai_spinner.Spinner(
            set="galaxy", rate=2.0, speed=3.0
        ).to_plotly_json()["props"]
        assert node["speed"] == 3.0
        assert node["rate"] == 2.0

    def test_playing_false(self):
        node = dlc.ai_spinner.Spinner(set="galaxy", playing=False).to_plotly_json()["props"]
        assert node["playing"] is False

    def test_native_paused_wins(self):
        node = dlc.ai_spinner.Spinner(
            set="galaxy", playing=False, paused=False
        ).to_plotly_json()["props"]
        assert node["paused"] is False
        assert node["playing"] is False


PROBE = """
async function sample() {
    const out = {};
    for (const root of document.querySelectorAll('[data-probe]')) {
        const c = root.querySelector('canvas');
        if (!c) { out[root.dataset.probe] = {canvas: false}; continue; }
        // Off-screen canvases skip drawing; bring each into view first.
        c.scrollIntoView({block: 'center', inline: 'nearest'});
        await new Promise((r) => setTimeout(r, 200));
        const data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let ink = 0;
        for (let i = 0; i < data.length; i += 4) {
            if (data[i + 3] > 0) ink++;
        }
        const r = c.getBoundingClientRect();
        out[root.dataset.probe] = {
            canvas: true, width: c.width, height: c.height, ink,
            cssWidth: r.width, cssHeight: r.height,
            label: c.getAttribute('aria-label'), role: c.getAttribute('role'),
        };
    }
    return out;
}
return sample();
"""


def _start(dash_duo, probes, wait_ms=1500):
    app = Dash(__name__)
    app.layout = html.Div(
        [html.Div(node, **{"data-probe": key}) for key, node in probes],
        style={"display": "flex", "flexWrap": "wrap", "gap": "12px"},
    )
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe] canvas")
    dash_duo.driver.execute_script(f"return new Promise((r) => setTimeout(r, {wait_ms}));")
    return app


def test_ai_spinner_canvas_renders(dash_duo):
    """The canvas must draw non-blank pixels for representative styles and states."""
    probes = [
        (f"set/{s}", dlc.ai_spinner.Spinner(set=s, state="working", size=48))
        for s in ("matrix", "galaxy", "knot", "flame", "jelly")
    ]
    probes += [
        (f"state/{st}", dlc.ai_spinner.Spinner(set="galaxy", state=st, size=48))
        for st in STATES
    ]
    _start(dash_duo, probes)
    found = dash_duo.driver.execute_script(PROBE)
    for key, info in found.items():
        assert info.get("canvas"), f"{key}: no canvas"
        assert info.get("ink", 0) > 0, f"{key}: canvas is blank"
        assert info.get("cssWidth", 0) == 48, (key, info)
        assert info.get("cssHeight", 0) == 48, (key, info)
    assert found["state/searching"]["label"] == "Assistant is searching"
    assert found["state/searching"]["role"] == "img"


def test_default_size_is_64(dash_duo):
    _start(dash_duo, [("d", dlc.ai_spinner.Spinner(set="matrix"))])
    info = dash_duo.driver.execute_script(PROBE)["d"]
    assert (info["cssWidth"], info["cssHeight"]) == (64, 64)
    assert info["ink"] > 0


def test_state_callback_updates_live(dash_duo):
    """A Dash callback must be able to drive `state` without remounting."""
    app = Dash(__name__)
    app.layout = html.Div([
        html.Button("switch", id="btn", n_clicks=0),
        html.Div(
            dlc.ai_spinner.Spinner(id="spin", set="galaxy", state="working", size=48),
            **{"data-probe": "spin"},
        ),
    ])

    @app.callback(Output("spin", "state"), Input("btn", "n_clicks"))
    def go(n):
        return "composing" if n else "working"

    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe] canvas")
    dash_duo.driver.execute_script("return new Promise((r) => setTimeout(r, 800));")
    first = dash_duo.driver.execute_script(PROBE)["spin"]
    assert first["label"] == "Assistant is working"
    dash_duo.find_element("#btn").click()
    dash_duo.wait_for_element("[data-probe] canvas")
    dash_duo.driver.execute_script("return new Promise((r) => setTimeout(r, 800));")
    second = dash_duo.driver.execute_script(PROBE)["spin"]
    assert second["canvas"]
    assert second["ink"] > 0
    assert second["label"] == "Assistant is composing"


def test_set_and_color_reach_the_canvas(dash_duo):
    _start(dash_duo, [
        ("plain", dlc.ai_spinner.Spinner(set="galaxy", state="working", size=48, theme="dark")),
        ("tinted", dlc.ai_spinner.Spinner(
            set="galaxy", state="working", size=48, theme="dark", color="#f97316"
        )),
        ("compact", dlc.ai_spinner.Spinner(set="galaxy", state="working", size=24)),
    ])
    found = dash_duo.driver.execute_script(PROBE)
    assert found["plain"]["ink"] > 0
    assert found["tinted"]["ink"] > 0
    assert found["compact"]["cssWidth"] == 24
    assert found["compact"]["ink"] > 0


class TestGalleryControls:
    EXPECTED = [
        "set", "state", "size", "color", "rate", "playing", "theme",
        "start_at", "aria_label", "className",
    ]

    def _page(self, name="galaxy"):
        import gallery
        props = gallery.configurable_props(
            "ai_spinner", name, gallery.COMPONENT_LOOKUP[("ai_spinner", name)]
        )
        return gallery, props, gallery.default_values("ai_spinner", name, props)

    def test_controls_are_the_live_props(self):
        _gallery, props, _values = self._page()
        missing = [p for p in self.EXPECTED if p not in props]
        assert not missing, f"Gallery hid live ai_spinner controls: {missing}; got {props}"
        assert "speed" not in props
        assert "paused" not in props
        assert "decorative" not in props

    def test_defaults_keep_the_native_palette(self):
        gallery, _props, values = self._page()
        sent = gallery.sent_values("ai_spinner", "galaxy", values)
        assert sent == {"size": 64}, sent
        snippet = gallery.build_snippet("ai_spinner", "galaxy", sent)
        assert "dlc.ai_spinner.Spinner" in snippet
        assert 'set="galaxy"' in snippet
        assert "size=64" in snippet
        assert "color=" not in snippet
        assert "state=" not in snippet

    def test_changed_controls_reach_the_snippet(self):
        gallery, _props, values = self._page("knot")
        sent = gallery.sent_values("ai_spinner", "knot", {
            **values,
            "set": "flame",
            "state": "composing",
            "color": "#417add",
            "rate": 2.0,
            "playing": False,
        })
        snippet = gallery.build_snippet("ai_spinner", "knot", sent)
        for part in ('set="flame"', 'state="composing"', 'color="#417add"', "rate=2.0", "playing=False"):
            assert part in snippet, snippet

    def test_every_set_has_a_detail_route(self):
        import gallery
        for name in SETS:
            assert gallery.parse_pathname(f"/c/ai_spinner/{name}") == (
                "detail", "ai_spinner", name
            )

    def test_overview_is_a_representative_subset(self):
        import gallery
        cards = gallery.family_grids(
            "ai_spinner", gallery.FAMILY_LOOKUP["ai_spinner"][1]
        )
        # One grid, 18 representative cards, not all 72.
        names = [getattr(c, "data-name") for c in cards[0].children]
        assert names == list(ai_spinner.OVERVIEW_SETS)
        assert len(names) == 18

    def test_no_spinner_in_the_header_brand_mark(self):
        import gallery
        assert all(
            skip in gallery.MARK_SKIP
            for skip in (("ai_spinner", s) for s in SETS)
        )


def test_gallery_detail_shows_ai_spinner_controls(dash_duo):
    """The /c/ai_spinner/<set> page must render live controls and keep native ink."""
    from dash.testing.application_runners import import_app

    app = import_app("gallery")
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(1440, 1200)
    dash_duo.driver.get(dash_duo.server_url + "/c/ai_spinner/galaxy")
    dash_duo.wait_for_element("#detail-preview")
    dash_duo.wait_for_element("#detail-controls")

    labels = dash_duo.driver.execute_script("""
        return document.querySelector('#detail-controls').textContent;
    """)
    for title in ("Style", "State", "Size", "Color", "Rate", "Playing"):
        assert title in labels, f"Missing gallery control {title!r} on /c/ai_spinner/galaxy"

    snippet = dash_duo.find_element("#detail-snippet").text
    assert "dlc.ai_spinner.Spinner" in snippet
    assert 'set="galaxy"' in snippet or "set='galaxy'" in snippet
    assert "size=64" in snippet
    assert "color=" not in snippet

    preview = dash_duo.driver.execute_script("""
        const c = document.querySelector('#detail-preview canvas');
        if (!c) return {found: false};
        const data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let ink = 0;
        for (let i = 0; i < data.length; i += 4) if (data[i + 3] > 0) ink++;
        return {found: true, ink, label: c.getAttribute('aria-label')};
    """)
    assert preview.get("found"), "no canvas in the detail preview"
    assert preview["ink"] > 0
    assert preview["label"] == "Assistant is working"
