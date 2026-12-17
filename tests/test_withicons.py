"""Tests for the withicons family wrap (@withicons/loaders 0.6.0).

Upstream loads 33 of its 34 art styles through a dynamic import (~27 MB). The
build keeps `line` behind it and bundles three more, so these tests also
check that no async chunk is emitted and that every offered variant paints.
"""
from __future__ import annotations

import json
from pathlib import Path

import dash
from dash import Dash, html

import dash_loading_components as dlc

dash._dash_renderer._set_react_version("19.2.4")
from dash_loading_components import withicons
from dash_loading_components.registry import COMPONENT_LOOKUP, list_libraries, list_spinners

PACKAGE = Path(dlc.__file__).parent
REPO = PACKAGE.parent


class TestWrap:
    def test_registered(self):
        assert "withicons" in list_libraries()
        assert list_spinners("withicons") == withicons.LOADERS
        assert len(withicons.LOADERS) == len(set(withicons.LOADERS)) == 50

    def test_names_are_upstreams_fifty(self):
        """Every offered name is a catalog loader outside upstream's morph group."""
        catalog = json.loads((REPO / "node_modules/@withicons/loaders/dist/catalog.json").read_text())
        upstream = {c["name"] for c in catalog if c["group"] != "morph"}
        assert upstream == set(withicons.LOADERS)

    def test_registry_builds_the_name(self):
        node = COMPONENT_LOOKUP[("withicons", "coffee")](size=64).to_plotly_json()["props"]
        assert node == {"name": "coffee", "size": 64}

    def test_no_flat_unprefixed_export(self):
        assert not hasattr(dlc, "Loader")
        assert callable(dlc.WithiconsLoader) and callable(dlc.WithiconsMorph)

    def test_every_shipped_name_and_variant_is_a_valid_prop_value(self):
        for name in withicons.LOADERS:
            for variant in withicons.VARIANTS:
                withicons.Loader(name=name, variant=variant)

    def test_pinned_exactly(self):
        package = json.loads((REPO / "package.json").read_text())
        assert package["dependencies"]["@withicons/loaders"] == "0.6.0"

    def test_no_async_chunk_is_shipped(self):
        assert not list(PACKAGE.glob("async-*"))
        assert (PACKAGE / "dash_loading_components.min.js").stat().st_size < 3_000_000


PROBE = """
const out = {};
document.querySelectorAll('[data-probe]').forEach((root) => {
    const svg = root.querySelector('svg');
    if (!svg) { out[root.dataset.probe] = {svg: false}; return; }
    const r = svg.getBoundingClientRect();
    const shape = svg.querySelector('path, circle, rect, line, ellipse');
    out[root.dataset.probe] = {
        svg: true, width: r.width, height: r.height, html: svg.outerHTML,
        shapes: svg.querySelectorAll('path, circle, rect, line, ellipse, polygon').length,
        stroke: shape ? getComputedStyle(shape).stroke : null,
        fill: shape ? getComputedStyle(shape).fill : null,
        ink: getComputedStyle(svg).color,
        label: svg.closest('[role=progressbar]') && svg.closest('[role=progressbar]').getAttribute('aria-label'),
        anim: [...svg.querySelectorAll('*')].map((e) => getComputedStyle(e).animationPlayState),
    };
});
return out;
"""


def _start(dash_duo, probes, wait_ms=600):
    app = Dash(__name__)
    app.layout = html.Div([html.Div(node, **{"data-probe": key}) for key, node in probes])
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe] svg", timeout=10)
    dash_duo.driver.execute_script(f"return new Promise((r) => setTimeout(r, {wait_ms}));")
    return app


def test_every_variant_paints_an_svg_and_differs(dash_duo):
    """A bare import can be tree-shaken away and an unbundled style would stay
    an empty box: each variant must draw, and draw its own art."""
    probes = [(f"{v}/{n}", withicons.Loader(name=n, variant=v, size=64))
              for v in withicons.VARIANTS for n in ("spinner", "coffee")]
    _start(dash_duo, probes)
    found = dash_duo.driver.execute_script(PROBE)
    for key, info in found.items():
        assert info["svg"], f"{key}: no svg"
        assert info["shapes"] > 0, f"{key}: empty svg"
        assert (info["width"], info["height"]) == (64, 64), key
        assert info["label"] == "Loading", key
    html_of = {k: v["html"] for k, v in found.items()}
    assert len(set(html_of.values())) == len(html_of), "two name/variant pairs drew the same svg"
    assert dash_duo.get_logs() == []


def test_name_color_and_size_change_the_render(dash_duo):
    _start(dash_duo, [
        ("base", withicons.Loader(name="rocket", color="#ff0000")),
        ("name", withicons.Loader(name="gears", color="#ff0000")),
        ("color", withicons.Loader(name="rocket", color="#0000ff")),
        ("size", withicons.Loader(name="rocket", color="#ff0000", size=96)),
    ])
    f = dash_duo.driver.execute_script(PROBE)
    assert f["base"]["html"] != f["name"]["html"]
    assert f["base"]["ink"] == "rgb(255, 0, 0)" and f["color"]["ink"] == "rgb(0, 0, 255)"
    assert f["base"]["width"] == 48 and f["size"]["width"] == 96
    assert dash_duo.get_logs() == []


def test_rate_and_playing_reach_the_animation(dash_duo):
    _start(dash_duo, [
        ("normal", withicons.Loader(name="spinner")),
        ("fast", withicons.Loader(name="spinner", rate=2.0)),
        ("paused", withicons.Loader(name="spinner", playing=False)),
    ])
    f = dash_duo.driver.execute_script(PROBE)
    assert f["normal"]["html"] != f["fast"]["html"]
    assert f["normal"]["html"] != f["paused"]["html"]
    assert "paused" in f["paused"]["anim"] and "paused" not in f["normal"]["anim"]
    assert dash_duo.get_logs() == []


def test_morph_paints_offline_with_loader_items(dash_duo):
    _start(dash_duo, [
        ("zoom", withicons.Morph(items=["loader:spinner", "loader:clock"], effect="zoom")),
        ("fade", withicons.Morph(items=["loader:spinner", "loader:clock"], effect="fade")),
    ])
    f = dash_duo.driver.execute_script(PROBE)
    assert f["zoom"]["svg"] and f["zoom"]["shapes"] > 0
    assert f["zoom"]["html"] != f["fade"]["html"]
    assert dash_duo.get_logs() == []
