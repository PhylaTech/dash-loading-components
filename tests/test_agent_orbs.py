"""Tests for the agent_orbs family wrap (@yogesharc/thinking-orbs).

Checks: prop passthrough, the registry holding exactly the nine states, the
gallery offering only tested combinations, and in a real browser that every
offered state/variant/shape/render paints (the component must survive
webpack's tree shaking and the string-to-object mapping for `shape` and
`render`), that `size`, `color` and `label` reach the SVG, and that `shape`,
`render`, `variant`, `rate` and `playing` change or hold the drawn frame.
"""
from __future__ import annotations

import time

import dash
from dash import Dash, html

import dash_loading_components as dlc

dash._dash_renderer._set_react_version("19.2.4")
from dash_loading_components import agent_orbs
from dash_loading_components.registry import COMPONENT_LOOKUP, list_libraries, list_spinners

STATES = [
    "idle", "working", "reasoning", "searching", "background",
    "using", "retrying", "compacting", "waiting",
]

OPTIONS = {
    "state": "using",
    "variant": "scroll",
    "size": 32,
    "speed": 1.25,
    "paused": True,
    "color": "#123456",
    "shape": "cube",
    "render": "halftone",
    "density": 1.5,
    "dot_size": 0.7,
    "tilt": 45,
    "direction": "down-left",
    "label": "Using a tool",
    "rate": 2.0,
    "playing": False,
}


class TestProps:
    def test_all_options_recorded(self):
        node = dlc.agent_orbs.Orb(**OPTIONS).to_plotly_json()["props"]
        for prop, value in OPTIONS.items():
            assert node[prop] == value, f"{prop}: expected {value!r}, got {node.get(prop)!r}"

    def test_available_properties_cover_the_api(self):
        assert not set(OPTIONS) - set(dlc.agent_orbs.Orb().available_properties)

    def test_defaults_unset(self):
        assert dlc.agent_orbs.Orb().to_plotly_json()["props"] == {}

    def test_shape_and_render_enums_match_the_python_lists(self):
        """The generated docstring carries the React oneOf, so the two lists cannot drift."""
        doc = dlc.agent_orbs.Orb.__doc__
        for option in agent_orbs.ORB_SHAPES + agent_orbs.ORB_RENDERS:
            assert f"'{option}'" in doc, option
        for variants in agent_orbs.ORB_VARIANTS.values():
            for variant in variants:
                assert f"'{variant}'" in doc, variant


class TestRegistry:
    def test_in_libraries(self):
        assert "agent_orbs" in list_libraries()

    def test_exactly_the_nine_states(self):
        assert list_spinners("agent_orbs") == STATES
        assert agent_orbs.ORB_STATES == STATES

    def test_registry_builds_the_state(self):
        node = COMPONENT_LOOKUP[("agent_orbs", "reasoning")](size=20).to_plotly_json()["props"]
        assert node == {"state": "reasoning", "size": 20}

    def test_variants_are_upstreams_twenty_three(self):
        """Nine states, 23 variants counting each state's default (upstream's README)."""
        assert sum(len(v) for v in agent_orbs.ORB_VARIANTS.values()) - len(STATES) == 14
        assert sorted(agent_orbs.ORB_VARIANTS) == sorted(STATES)

    def test_no_flat_export_clash_with_thinking_orbs(self):
        assert callable(dlc.AgentOrbsOrb)
        assert dlc.AgentOrbsOrb is not dlc.ThinkingOrbsOrb
        assert not hasattr(dlc, "Orb")


# The painted dots of one orb: every child that draws (r > 0 for circles; the
# flat renders and mesh draw lines and paths), plus the svg's own attributes.
PROBE = """
const out = {};
document.querySelectorAll('[data-probe]').forEach((root) => {
    const svg = root.querySelector('svg');
    if (!svg) { out[root.dataset.probe] = {svg: false}; return; }
    const drawn = [...svg.querySelectorAll('*')];
    const first = drawn[0];
    const r = svg.getBoundingClientRect();
    out[root.dataset.probe] = {
        svg: true, count: drawn.length, markup: svg.innerHTML,
        width: svg.getAttribute('width'), height: svg.getAttribute('height'),
        cssWidth: r.width, cssHeight: r.height,
        fill: first ? getComputedStyle(first).fill : null,
        role: svg.getAttribute('role'), label: svg.getAttribute('aria-label'),
        hidden: svg.getAttribute('aria-hidden'),
    };
});
return out;
"""

def _console_errors(dash_duo):
    """Browser console errors, less the renderer's own. The first Dash app a test
    session starts picks up every callback the gallery module registered globally
    (once gallery is imported) and the renderer logs each one against a layout
    that has none of its ids; that is the session's first app, not this component."""
    return [log for log in dash_duo.get_logs() if "dash_renderer" not in log["message"]]


# One still frame is deterministic once the clock is pinned.
FROZEN_CLOCK = "<head><script>Math.random = () => 0.5; performance.now = () => 1000</script>"


def _start(dash_duo, probes, wait_ms=800, frozen=False):
    app = Dash(__name__)
    if frozen:
        app.index_string = app.index_string.replace("<head>", FROZEN_CLOCK, 1)
    app.layout = html.Div([html.Div(node, **{"data-probe": key}) for key, node in probes])
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe] svg")
    dash_duo.driver.set_script_timeout(60)
    dash_duo.driver.execute_script(f"return new Promise((r) => setTimeout(r, {wait_ms}));")
    return app


def test_every_state_paints_an_svg(dash_duo):
    """A bare import can be tree-shaken away; every state must draw dots."""
    _start(dash_duo, [(s, dlc.agent_orbs.Orb(state=s)) for s in STATES])
    found = dash_duo.driver.execute_script(PROBE)
    for state in STATES:
        assert found[state]["svg"], state
        assert found[state]["count"] > 0, f"{state}: nothing drawn"
    assert _console_errors(dash_duo) == []


def test_size_color_and_label_reach_the_svg(dash_duo):
    _start(dash_duo, [
        ("default", dlc.agent_orbs.Orb(state="working")),
        ("s12", dlc.agent_orbs.Orb(state="working", size=12)),
        ("s96", dlc.agent_orbs.Orb(state="working", size=96)),
        ("s256", dlc.agent_orbs.Orb(state="working", size=256)),
        ("tinted", dlc.agent_orbs.Orb(state="working", color="#123456")),
        ("named", dlc.agent_orbs.Orb(state="working", color="rebeccapurple")),
        ("inherit", html.Div(dlc.agent_orbs.Orb(state="working"), style={"color": "rgb(1, 2, 3)"})),
        ("labelled", dlc.agent_orbs.Orb(state="working", label="Thinking")),
    ])
    found = dash_duo.driver.execute_script(PROBE)
    # Upstream's own default, 20, then any pixel size.
    assert (found["default"]["cssWidth"], found["default"]["cssHeight"]) == (20, 20)
    for key, px in (("s12", 12), ("s96", 96), ("s256", 256)):
        assert (found[key]["cssWidth"], found[key]["cssHeight"]) == (px, px), key
        assert found[key]["count"] > 0, key
    # The orb draws in currentColor: color tints it, any CSS syntax, and unset inherits.
    assert found["tinted"]["fill"] == "rgb(18, 52, 86)"
    assert found["named"]["fill"] == "rgb(102, 51, 153)"
    assert found["inherit"]["fill"] == "rgb(1, 2, 3)"
    assert (found["labelled"]["role"], found["labelled"]["label"]) == ("img", "Thinking")
    assert found["default"]["role"] is None and found["default"]["hidden"] == "true"
    assert _console_errors(dash_duo) == []


def test_shape_render_variant_and_direction_change_the_drawing(dash_duo):
    """Playing, so each orb is a few frames in: at frame zero some variants of a
    state start from the same pose."""
    probes = [(f"shape-{s}", dlc.agent_orbs.Orb(state="working", shape=s)) for s in agent_orbs.ORB_SHAPES]
    probes += [(f"render-{r}", dlc.agent_orbs.Orb(state="working", render=r)) for r in agent_orbs.ORB_RENDERS]
    probes += [(f"variant-{v}", dlc.agent_orbs.Orb(state="using", variant=v)) for v in agent_orbs.ORB_VARIANTS["using"]]
    probes += [(f"direction-{d}", dlc.agent_orbs.Orb(state="using", variant="scroll", direction=d))
               for d in ("up", "down")]
    _start(dash_duo, probes, wait_ms=1500)
    found = dash_duo.driver.execute_script(PROBE)
    # Every option is a different drawing from its siblings, so the string
    # really did map to an upstream object (an unmapped one would be a sphere).
    for group in ("shape", "render", "variant"):
        keys = [k for k in found if k.startswith(group + "-")]
        markups = {found[k]["markup"] for k in keys}
        assert len(markups) == len(keys), f"{group}: two options drew the same frame"
    assert found["direction-up"]["markup"] != found["direction-down"]["markup"]
    assert _console_errors(dash_duo) == []


def _offered(state, prop):
    import gallery
    return gallery.prop_spec("agent_orbs", prop, state)["options"]


def test_every_offered_combination_paints(dash_duo):
    """The gallery offers every state x shape x render it has not held back, and
    every variant. Upstream warns that not every state suits every shape or
    render, so the unsuited ones are listed in gallery.AGENT_ORBS_UNSUITED and
    everything left is drawn here, one still frame each."""
    probes = []
    for state in STATES:
        for shape in _offered(state, "shape"):
            for render in _offered(state, "render"):
                probes.append((f"{state}/default/{shape}/{render}", dlc.agent_orbs.Orb(
                    state=state, shape=shape, render=render, size=24, playing=False)))
        for variant in agent_orbs.ORB_VARIANTS[state]:
            probes.append((f"{state}/{variant}/sphere/circles", dlc.agent_orbs.Orb(
                state=state, variant=variant, size=24, playing=False)))
    _start(dash_duo, probes, wait_ms=2000, frozen=True)
    found = dash_duo.driver.execute_script(PROBE)
    blank = [key for key, _node in probes if not found.get(key, {}).get("count")]
    assert not blank, f"{len(blank)} offered combinations draw nothing: {blank[:10]}"


SNAPSHOT = "return Object.fromEntries([...document.querySelectorAll('[data-probe] svg')].map((s) => [s.parentElement.parentElement.dataset.probe, s.innerHTML]));"


def test_playing_false_freezes_the_frame(dash_duo):
    """A playing orb animates; a paused one holds its frame; an explicit native
    `paused` wins over `playing`."""
    _start(dash_duo, [
        ("playing", dlc.agent_orbs.Orb(state="working", size=48)),
        ("paused", dlc.agent_orbs.Orb(state="working", size=48, playing=False)),
        ("native", dlc.agent_orbs.Orb(state="working", size=48, playing=False, paused=False)),
    ])
    driver = dash_duo.driver
    first = driver.execute_script(SNAPSHOT)
    driver.execute_script("return new Promise((r) => setTimeout(r, 400));")
    second = driver.execute_script(SNAPSHOT)
    assert first["playing"] != second["playing"]
    assert first["paused"] == second["paused"]
    assert first["native"] != second["native"]


def test_rate_runs_the_orb_faster_and_native_speed_wins(dash_duo):
    """Orbs of one look share a clock that advances by speed, so orbs at the
    same speed draw the same frame at the same instant and a faster one is
    elsewhere in its cycle. `speed` beats `rate`."""
    _start(dash_duo, [
        ("one", dlc.agent_orbs.Orb(state="working", size=48)),
        ("also-one", dlc.agent_orbs.Orb(state="working", size=48, rate=1.0)),
        ("rate", dlc.agent_orbs.Orb(state="working", size=48, rate=2.5)),
        ("speed", dlc.agent_orbs.Orb(state="working", size=48, speed=2.5)),
        ("both", dlc.agent_orbs.Orb(state="working", size=48, rate=1.0, speed=2.5)),
    ], wait_ms=1500)
    found = dash_duo.driver.execute_script(PROBE)
    assert found["one"]["markup"] == found["also-one"]["markup"]
    assert found["rate"]["markup"] != found["one"]["markup"]
    assert found["speed"]["markup"] == found["rate"]["markup"]
    assert found["both"]["markup"] == found["speed"]["markup"]


class TestGalleryControls:
    """The detail page offers only controls that act, and starts at upstream's look."""

    def _page(self, name="working"):
        import gallery
        props = gallery.configurable_props("agent_orbs", name, gallery.COMPONENT_LOOKUP[("agent_orbs", name)])
        return gallery, props, gallery.default_values("agent_orbs", name, props)

    def test_controls_are_the_live_props(self):
        _gallery, props, _values = self._page("working")
        assert props == ["size", "color", "rate", "playing", "variant", "shape", "render",
                         "density", "dot_size", "tilt", "label", "className"]

    def test_direction_only_steers_using_and_waiting_has_no_variant(self):
        assert "direction" in self._page("using")[1]
        assert "direction" not in self._page("searching")[1]
        assert "variant" not in self._page("waiting")[1]

    def test_variant_options_are_the_states_own(self):
        gallery, _props, _values = self._page("using")
        assert gallery.prop_spec("agent_orbs", "variant", "using")["options"] == agent_orbs.ORB_VARIANTS["using"]
        assert gallery.prop_spec("agent_orbs", "variant", "compacting")["options"] == ["default", "squeeze", "fuse"]

    def test_unsuited_pairings_are_not_offered(self):
        assert "torus" not in _offered("using", "shape")
        assert "torus" in _offered("working", "shape")
        assert _offered("using", "render") == agent_orbs.ORB_RENDERS

    def test_defaults_match_the_bare_component(self):
        gallery, _props, values = self._page()
        sent = gallery.sent_values("agent_orbs", "working", values)
        assert sent == {"size": 48, "color": "#f97316"}
        snippet = gallery.build_snippet("agent_orbs", "working", sent)
        assert 'dlc.agent_orbs.Orb(state="working", size=48, color="#f97316")' in snippet

    def test_changed_controls_reach_the_snippet(self):
        gallery, _props, values = self._page("using")
        sent = gallery.sent_values("agent_orbs", "using", {
            **values, "variant": "scroll", "shape": "cube", "render": "halftone",
            "direction": "down", "tilt": 45, "rate": 2.0,
        })
        snippet = gallery.build_snippet("agent_orbs", "using", sent)
        for part in ('variant="scroll"', 'shape="cube"', 'render="halftone"',
                     'direction="down"', "tilt=45", "rate=2.0"):
            assert part in snippet, snippet

    def test_every_state_has_a_blurb_and_a_route(self):
        import gallery
        for state in STATES:
            assert gallery.AGENT_ORBS_BLURBS[state] == gallery.description_for("agent_orbs", state, "agent-orbs")
            assert gallery.parse_pathname(f"/c/agent_orbs/{state}") == ("detail", "agent_orbs", state)

    def test_no_orb_in_the_header_brand_mark(self):
        import gallery
        assert all(("agent_orbs", s) in gallery.MARK_SKIP for s in STATES)


def test_page_defaults_draw_like_the_bare_component(dash_duo):
    """The page starts at what `dlc.agent_orbs.Orb(state=..., size=, color=)` draws."""
    import gallery
    probes = []
    for state in STATES:
        component = gallery.COMPONENT_LOOKUP[("agent_orbs", state)]
        props = gallery.configurable_props("agent_orbs", state, component)
        values = gallery.default_values("agent_orbs", state, props)
        explicit = {k: v for k, v in values.items() if v not in ("", None)}
        probes.append((f"{state}/gallery", gallery.instantiate("agent_orbs", state, {**explicit, "playing": False})))
        probes.append((f"{state}/upstream", component(size=values["size"], color=values["color"], playing=False)))
    _start(dash_duo, probes, frozen=True)
    found = dash_duo.driver.execute_script(PROBE)
    drift = [s for s in STATES if found[f"{s}/gallery"]["markup"] != found[f"{s}/upstream"]["markup"]]
    assert not drift, drift


def test_gallery_detail_and_search(dash_duo):
    from dash.testing.application_runners import import_app
    from selenium.webdriver.common.keys import Keys

    dash_duo.start_server(import_app("gallery"))
    driver = dash_duo.driver
    driver.set_window_size(1440, 1200)
    driver.get(dash_duo.server_url + "/c/agent_orbs/using")
    dash_duo.wait_for_element("#detail-preview svg")
    dash_duo.wait_for_contains_text("#detail-snippet", "dlc.agent_orbs.Orb")
    labels = driver.execute_script("return document.querySelector('#detail-controls').textContent")
    for title in ("Size", "Color", "Rate", "Playing", "Variant", "Shape", "Render", "Density", "Dot size",
                  "Tilt", "Direction", "Label"):
        assert title in labels, title
    assert "Theme" not in labels

    # Search: the orb row shows the family icon, and the icon file and rule exist.
    driver.get(dash_duo.server_url + "/")
    dash_duo.wait_for_element("#site-search[role=combobox]")  # gallery.js has hooked the input
    dash_duo.find_element("#site-search").send_keys("compacting")
    # The list is rebuilt on every keystroke: wait for the settled one.
    group = "return [...document.querySelectorAll('.dlc-search-option .dlc-search-group')].map((e) => e.textContent)"
    for _ in range(40):
        groups = driver.execute_script(group)
        if groups == ["dlc.agent_orbs"]:
            break
        time.sleep(0.1)
    assert groups == ["dlc.agent_orbs"]
    for _ in range(40):
        icon = driver.execute_script(
            "return !!document.querySelector('.dlc-search-option[href=\"/c/agent_orbs/compacting\"] .dlc-search-preview .dlc-icon-agent_orbs')")
        if icon:
            break
        time.sleep(0.1)
    assert icon
    assert "icons/agent_orbs.svg" in driver.execute_script(
        "return getComputedStyle(document.querySelector('.dlc-icon-agent_orbs')).getPropertyValue('--dlc-icon')")
    dash_duo.find_element("#site-search").send_keys(Keys.ARROW_DOWN, Keys.ENTER)
    dash_duo.wait_for_text_to_equal("h1", "compacting", timeout=20)
    assert driver.current_url.endswith("/c/agent_orbs/compacting")
    assert _console_errors(dash_duo) == []
