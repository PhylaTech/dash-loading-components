"""dlc.ascii_reveal: a wrapper that follows Dash's loading state, and its skeleton.

`Reveal` is not a spinner, so the catalog-wide tests do not reach it. What has
to hold here: it turns loading on its own while a callback updates something
inside it, the new content decodes in rather than popping in, an explicit
`loading` wins, and `delay_show` keeps fast callbacks quiet.

Upstream hides text it is about to decode with a `data-ar-t` attribute on the
element holding it, and sets `aria-busy` on the wrapper while loading. Both are
read here as the only DOM trace of a canvas effect; ascii-reveal is pinned
exactly, so a rename shows up as a failure on the bump.
"""
import time

import dash
from dash import Dash, Input, Output, html

import dash_loading_components as dlc

dash._dash_renderer._set_react_version("19.2.4")

SLOW = 1.0

# Every 10ms, for each wrapper: is it busy, how many elements have their text
# hidden for a decode (the wrapper itself counts: its own text is its child),
# and what it says.
SAMPLER = """
window.samples = [];
setInterval(() => {
  const now = {};
  document.querySelectorAll('[data-watch] > div').forEach((el) => {
    now[el.id] = {
      busy: el.getAttribute('aria-busy') === 'true',
      hidden: el.querySelectorAll('[data-ar-t]').length + (el.hasAttribute('data-ar-t') ? 1 : 0),
      text: el.textContent,
    };
  });
  window.samples.push(now);
}, 10);
"""


def _console_errors(dash_duo):
    """Browser console errors, less the renderer's own (see tests/test_agent_orbs.py)."""
    return [log for log in dash_duo.get_logs() if "dash_renderer" not in log["message"]]


def _samples(dash_duo, key):
    return [s[key] for s in dash_duo.driver.execute_script("return window.samples") if key in s]


def _start(dash_duo, app):
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-watch] > div")
    time.sleep(1.0)  # the mount reveal finishes
    dash_duo.driver.execute_script(SAMPLER)


def test_reveal_follows_dash_loading_and_decodes_the_new_content(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("load", id="go"),
            # A descendant written by a callback, starting from a skeleton.
            dlc.ascii_reveal.Reveal(html.Div(dlc.ascii_reveal.Skeleton(lines=2), id="inner"), id="skeleton"),
            # A descendant holding text already.
            dlc.ascii_reveal.Reveal(html.Div("old text", id="inner-text"), id="text"),
            # The wrapper's own children.
            dlc.ascii_reveal.Reveal("old children", id="own"),
            # No callback touches this one.
            dlc.ascii_reveal.Reveal("bystander", id="idle"),
        ],
        **{"data-watch": ""},
    )

    @app.callback(
        Output("inner", "children"), Output("inner-text", "children"), Output("own", "children"),
        Input("go", "n_clicks"), prevent_initial_call=True,
    )
    def load(n_clicks):
        time.sleep(SLOW)
        return html.P("new report"), "new text", "new children"

    _start(dash_duo, app)
    dash_duo.find_element("#go").click()
    time.sleep(SLOW + 2.0)

    for key, new in (("skeleton", "new report"), ("text", "new text"), ("own", "new children")):
        samples = _samples(dash_duo, key)
        assert any(s["busy"] and new not in s["text"] for s in samples), f"{key} never went busy"
        # The renderer clears its loading state before it applies the result.
        # Decoding the moment loading clears would decode the old content and
        # let the new pop in, never hidden.
        assert any(new in s["text"] and s["hidden"] for s in samples), f"{key}: new content was not decoded"
        assert samples[-1] == {"busy": False, "hidden": 0, "text": new}, (key, samples[-1])

    assert not any(s["busy"] or s["hidden"] for s in _samples(dash_duo, "idle"))
    assert _console_errors(dash_duo) == []


def test_explicit_loading_wins_and_delay_show_spares_fast_callbacks(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("load", id="go"),
            dlc.ascii_reveal.Reveal(html.Div("pinned off", id="off-out"), id="off", loading=False),
            dlc.ascii_reveal.Reveal("pinned on", id="on", loading=True),
            dlc.ascii_reveal.Reveal(html.Div("quick", id="quick-out"), id="quick", delay_show=600),
            dlc.ascii_reveal.Reveal(html.Div("slow", id="slow-out"), id="slow", delay_show=300),
        ],
        **{"data-watch": ""},
    )

    @app.callback(Output("off-out", "children"), Output("slow-out", "children"),
                  Input("go", "n_clicks"), prevent_initial_call=True)
    def slow(n_clicks):
        time.sleep(SLOW)
        return "off done", "slow done"

    @app.callback(Output("quick-out", "children"), Input("go", "n_clicks"), prevent_initial_call=True)
    def quick(n_clicks):
        time.sleep(0.1)
        return "quick done"

    _start(dash_duo, app)
    dash_duo.find_element("#go").click()
    time.sleep(SLOW + 2.0)

    off, on, quick_, slow_ = (_samples(dash_duo, key) for key in ("off", "on", "quick", "slow"))
    assert not any(s["busy"] or s["hidden"] for s in off)
    assert off[-1]["text"] == "off done"
    assert all(s["busy"] for s in on)
    assert not any(s["busy"] or s["hidden"] for s in quick_)
    assert quick_[-1]["text"] == "quick done"
    assert any(s["busy"] for s in slow_)
    assert slow_[-1] == {"busy": False, "hidden": 0, "text": "slow done"}
    assert _console_errors(dash_duo) == []


SKELETON = """
const out = {};
document.querySelectorAll('[data-probe]').forEach((root) => {
  const el = root.firstElementChild;
  const block = el.querySelector('.ars-block');
  out[root.dataset.probe] = {
    classes: el.className,
    lines: el.querySelectorAll('.ars-line').length,
    widths: [...el.querySelectorAll('.ars-line')].map((l) => l.style.width),
    pattern: el.querySelector('.ars-base').textContent.slice(0, 24),
    block: block && [block.style.width, block.style.height, getComputedStyle(block).borderTopLeftRadius,
                     block.querySelector('.ars-base').textContent.split('\\n').length],
    canvas: !!el.querySelector('canvas'),
    color: getComputedStyle(el).color,
    hiddenFromReaders: el.getAttribute('aria-hidden'),
  };
});
return out;
"""


def test_skeleton_props_reach_the_markup(dash_duo):
    probes = {
        "bare": dlc.ascii_reveal.Skeleton(),
        **{v: dlc.ascii_reveal.Skeleton(variant=v) for v in dlc.ascii_reveal.SKELETON_VARIANTS},
        "lines": dlc.ascii_reveal.Skeleton(lines=5, widths=["50%", 120]),
        "seed": dlc.ascii_reveal.Skeleton(seed=7),
        "block": dlc.ascii_reveal.Skeleton(rows=4, width=64, height="48px", circle=True),
        "still": dlc.ascii_reveal.Skeleton(animate=False, color="rgb(249, 115, 22)", id="still", className="mine"),
    }
    app = Dash(__name__)
    app.layout = html.Div([html.Div(node, style={"width": 300}, **{"data-probe": key})
                           for key, node in probes.items()])
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe] .ars")
    time.sleep(0.5)
    found = dash_duo.driver.execute_script(SKELETON)

    assert found["bare"]["lines"] == 3 and found["bare"]["block"] is None
    assert found["bare"]["hiddenFromReaders"] == "true"
    assert found["bare"]["pattern"] == found["dither"]["pattern"]  # dither is the default
    patterns = {found[v]["pattern"] for v in dlc.ascii_reveal.SKELETON_VARIANTS}
    assert len(patterns) == len(dlc.ascii_reveal.SKELETON_VARIANTS), patterns
    for variant in dlc.ascii_reveal.SKELETON_VARIANTS:
        assert f"ars-{variant}" in found[variant]["classes"]

    assert found["lines"]["widths"] == ["50%", "120px", "50%", "120px", "50%"]
    assert found["seed"]["pattern"] != found["bare"]["pattern"]
    assert found["block"]["lines"] == 0
    assert found["block"]["block"] == ["64px", "48px", "50%", 4]

    assert found["bare"]["canvas"] and not found["still"]["canvas"]
    assert found["still"]["color"] == "rgb(249, 115, 22)"
    assert "mine" in found["still"]["classes"]
    assert dash_duo.find_element("#still")
    assert _console_errors(dash_duo) == []


def test_namespace_is_a_wrapper_not_a_spinner_family():
    assert dlc.ascii_reveal.Reveal is dlc.AsciiRevealReveal
    assert dlc.ascii_reveal.Skeleton is dlc.AsciiRevealSkeleton
    # The registry is the spinner catalog: everything in it takes size, color,
    # rate and playing, which a wrapper around content cannot.
    assert "ascii_reveal" not in dlc.list_libraries()
    props = dlc.ascii_reveal.Reveal(rate=2.0, loading=True, delay_show=200).to_plotly_json()["props"]
    assert props == {"children": None, "rate": 2.0, "loading": True, "delay_show": 200}


def test_gallery_page_and_search(dash_duo):
    from dash.testing.application_runners import import_app
    from selenium.webdriver.common.keys import Keys

    dash_duo.start_server(import_app("gallery"))
    driver = dash_duo.driver
    driver.set_window_size(1440, 1200)
    driver.get(dash_duo.server_url + "/c/ascii_reveal/Reveal")

    # The card starts as skeletons and is filled by the page's slow callback.
    dash_duo.wait_for_element("#ar-card [data-ascii-skeleton]")
    dash_duo.wait_for_text_to_equal("#ar-card .dlc-ar-title", "loading-dev", timeout=10)
    dash_duo.wait_for_contains_text("#ar-snippet", "dlc.ascii_reveal.Reveal")
    assert "duration" not in dash_duo.find_element("#ar-snippet").text

    cinematic = [l for l in driver.find_elements("css selector", ".mantine-SegmentedControl-label")
                 if l.text == "cinematic"][0]
    cinematic.click()
    dash_duo.wait_for_contains_text("#ar-snippet", 'duration="cinematic"')
    dash_duo.wait_for_element("#ar-reveal[aria-busy=true]")
    dash_duo.wait_for_element("#ar-reveal:not([aria-busy])", timeout=10)

    dash_duo.find_element("#ar-load").click()
    dash_duo.wait_for_text_to_equal("#ar-card .dlc-ar-title", "ldrs", timeout=10)

    # Both components are in the search, with the family's icon.
    dash_duo.wait_for_element("#site-search[role=combobox]")
    dash_duo.find_element("#site-search").send_keys("ascii_reveal")
    titles = "return [...document.querySelectorAll('.dlc-search-option .dlc-search-title')].map((e) => e.textContent)"
    for _ in range(40):
        found = driver.execute_script(titles)
        if found == ["Reveal", "Skeleton"]:
            break
        time.sleep(0.1)
    assert found == ["Reveal", "Skeleton"]
    for _ in range(40):
        icons = driver.execute_script(
            "return document.querySelectorAll('.dlc-search-preview .dlc-icon-ascii_reveal').length")
        if icons == 2:
            break
        time.sleep(0.1)
    assert icons == 2
    assert "icons/ascii_reveal.svg" in driver.execute_script(
        "return getComputedStyle(document.querySelector('.dlc-icon-ascii_reveal')).getPropertyValue('--dlc-icon')")
    # The first row starts highlighted; one step down is Skeleton.
    dash_duo.find_element("#site-search").send_keys(Keys.ARROW_DOWN, Keys.ENTER)
    for _ in range(40):
        if driver.current_url.endswith("/c/ascii_reveal/Reveal#section-skeleton"):
            break
        time.sleep(0.1)
    assert driver.current_url.endswith("/c/ascii_reveal/Reveal#section-skeleton")
    time.sleep(0.5)
    top = driver.execute_script("return document.getElementById('section-skeleton').getBoundingClientRect().top")
    assert 0 <= top < 200, top  # scrolled to, clear of the 60px header
    assert _console_errors(dash_duo) == []
