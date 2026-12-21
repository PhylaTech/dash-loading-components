"""dlc.ascii_reveal: a wrapper that follows Dash's loading state, and its skeleton.

`Reveal` is not a spinner, so the catalog-wide tests do not reach it. What has
to hold here: it turns loading on its own while a callback updates something
inside it (through chained and background callbacks too), the new content
decodes in rather than popping in, an explicit `loading` wins, and every prop
does what it says in a browser, not only on its way to upstream.

The effect is drawn on canvases, so the page is instrumented before anything
loads (INSTRUMENT). Three traces come out of it:

- a sample every 10ms of each wrapper: `aria-busy` (upstream sets it while
  loading), how many elements have their text hidden for a decode (upstream
  marks them `data-ar-t`), how many canvases its overlay holds, how many Web
  Animations run on it, and its text;
- every change of `aria-busy`, exactly;
- every glyph `fillText` draws, and the fill colors used;
- when a glyph is first drawn over each `data-mark` element, which is where
  the wave is at that moment.

ascii-reveal is pinned exactly, so a renamed attribute shows up as a failure
on the bump.
"""
import time

import dash
import diskcache
import multiprocess
import pytest
from dash import MATCH, Dash, Input, Output, html
from dash.background_callback.managers.diskcache_manager import DiskcacheManager

import dash_loading_components as dlc

dash._dash_renderer._set_react_version("19.2.4")

SLOW = 1.0

INSTRUMENT = """
window.ar = {samples: [], glyphs: {}, styles: {}, draws: [], flips: []};
(() => {
  // Every change of aria-busy, exactly: a sample every 10ms can step over a
  // gap of a few milliseconds.
  new MutationObserver((records) => records.forEach((record) => {
    window.ar.flips.push([performance.now(), record.target.id, record.target.getAttribute('aria-busy') === 'true']);
  })).observe(document.documentElement, {attributes: true, attributeFilter: ['aria-busy'], subtree: true});
  const fill = CanvasRenderingContext2D.prototype.fillText;
  CanvasRenderingContext2D.prototype.fillText = function (text, x, y) {
    for (const glyph of String(text)) window.ar.glyphs[glyph] = true;
    window.ar.styles[this.fillStyle] = true;
    const canvas = this.canvas;
    if (canvas.isConnected) {
      // Where on the page this glyph lands: through the context's transform
      // into canvas pixels, then through the canvas's box.
      const box = canvas.getBoundingClientRect();
      const m = this.getTransform();
      const px = box.left + (m.a * x + m.e) * box.width / canvas.width;
      const py = box.top + (m.d * y + m.f) * box.height / canvas.height;
      document.querySelectorAll('[data-mark]').forEach((el) => {
        const b = el.getBoundingClientRect();
        if (px >= b.left && px <= b.right && py >= b.top && py <= b.bottom) {
          window.ar.draws.push([performance.now(), el.dataset.mark]);
        }
      });
    }
    return fill.apply(this, arguments);
  };
  setInterval(() => {
    const now = {t: performance.now()};
    document.querySelectorAll('[data-watch] > div').forEach((el) => {
      now[el.id] = {
        busy: el.getAttribute('aria-busy') === 'true',
        hidden: el.querySelectorAll('[data-ar-t]').length + (el.hasAttribute('data-ar-t') ? 1 : 0),
        canvases: el.querySelectorAll('.ar-overlay canvas').length,
        anims: el.getAnimations().length,
        text: el.textContent,
      };
    });
    window.ar.samples.push(now);
  }, 10);
  // Hold the main thread for `ms` in each of the next `frames` frames: a
  // device too slow for the effect.
  window.jank = (frames, ms) => {
    const step = () => {
      const start = performance.now();
      while (performance.now() - start < ms);
      if (--frames > 0) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
})();
"""


def make_app(children, **dash_options) -> Dash:
    """An instrumented app whose direct <div> children are the wrappers sampled."""
    app = Dash(__name__, **dash_options)
    app.index_string = app.index_string.replace("<head>", f"<head><script>{INSTRUMENT}</script>", 1)
    app.layout = html.Div(children, **{"data-watch": ""})
    return app


def _console_errors(dash_duo):
    """Browser console errors, less the renderer's own (see tests/test_agent_orbs.py)."""
    return [log for log in dash_duo.get_logs() if "dash_renderer" not in log["message"]]


def _start(dash_duo, app, settle=1.0):
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-watch] > div")
    time.sleep(settle)  # the mount reveal finishes


def _click(dash_duo, selector="#go"):
    """Click without the mouse (a real click would move the pointer upstream
    tracks for origin="pointer"). Returns the page clock at the click."""
    return dash_duo.driver.execute_script(
        "const t = performance.now(); document.querySelector(arguments[0]).click(); return t;", selector)


def _samples(dash_duo, key, since=0.0):
    return [{**s[key], "t": s["t"]} for s in dash_duo.driver.execute_script("return window.ar.samples")
            if key in s and s["t"] >= since]


def _flips(dash_duo, key, since=0.0):
    """[busy, ...] for each time the wrapper's aria-busy changed."""
    return [busy for at, target, busy in dash_duo.driver.execute_script("return window.ar.flips")
            if target == key and at >= since]


def _state(sample):
    return {k: sample[k] for k in ("busy", "hidden", "text")}


def _decode_ms(samples, new):
    """How long the decode of `new` ran: from the content landing to nothing hidden."""
    landed = next(s["t"] for s in samples if new in s["text"])
    done = next(s["t"] for s in samples if s["t"] > landed and new in s["text"] and not s["hidden"])
    return done - landed


# ---------------------------------------------------------------------------
# Following Dash
# ---------------------------------------------------------------------------

def app_follows_loading() -> Dash:
    app = make_app([
        html.Button("load", id="go"),
        # A descendant written by a callback, starting from a skeleton.
        dlc.ascii_reveal.Reveal(html.Div(dlc.ascii_reveal.Skeleton(lines=2), id="inner"), id="skeleton"),
        # A descendant holding text already.
        dlc.ascii_reveal.Reveal(html.Div("old text", id="inner-text"), id="text"),
        # The wrapper's own children.
        dlc.ascii_reveal.Reveal("old children", id="own"),
        # No callback touches this one.
        dlc.ascii_reveal.Reveal("bystander", id="idle"),
        # Only a clientside callback does: it answers in the same frame.
        dlc.ascii_reveal.Reveal(html.Div("old", id="instant-out"), id="instant"),
    ])
    app.clientside_callback("(n) => 'new instant'", Output("instant-out", "children"),
                            Input("go", "n_clicks"), prevent_initial_call=True)

    @app.callback(
        Output("inner", "children"), Output("inner-text", "children"), Output("own", "children"),
        Input("go", "n_clicks"), prevent_initial_call=True,
    )
    def load(n_clicks):
        time.sleep(SLOW)
        return html.P("new report"), "new text", "new children"

    return app


def test_reveal_follows_dash_loading_and_decodes_the_new_content(dash_duo):
    _start(dash_duo, app_follows_loading())
    clicked = _click(dash_duo)
    time.sleep(SLOW + 2.0)

    for key, new in (("skeleton", "new report"), ("text", "new text"), ("own", "new children")):
        samples = _samples(dash_duo, key, clicked)
        assert any(s["busy"] and new not in s["text"] for s in samples), f"{key} never went busy"
        # The renderer clears its loading state before it applies the result.
        # Decoding the moment loading clears would decode the old content and
        # let the new pop in, never hidden.
        assert any(new in s["text"] and s["hidden"] for s in samples), f"{key}: new content was not decoded"
        assert _state(samples[-1]) == {"busy": False, "hidden": 0, "text": new}, (key, samples[-1])

    assert not any(s["busy"] or s["hidden"] for s in _samples(dash_duo, "idle", clicked))
    instant = _samples(dash_duo, "instant", clicked)
    assert not any(s["busy"] or s["hidden"] for s in instant)
    assert instant[-1]["text"] == "new instant"
    assert _console_errors(dash_duo) == []


def app_explicit_and_delay() -> Dash:
    app = make_app([
        html.Button("load", id="go"),
        dlc.ascii_reveal.Reveal(html.Div("pinned off", id="off-out"), id="off", loading=False),
        dlc.ascii_reveal.Reveal("pinned on", id="on", loading=True),
        dlc.ascii_reveal.Reveal(html.Div("quick", id="quick-out"), id="quick", delay_show=600),
        dlc.ascii_reveal.Reveal(html.Div("slow", id="slow-out"), id="slow", delay_show=300),
    ])

    @app.callback(Output("off-out", "children"), Output("slow-out", "children"),
                  Input("go", "n_clicks"), prevent_initial_call=True)
    def slow(n_clicks):
        time.sleep(SLOW)
        return "off done", "slow done"

    @app.callback(Output("quick-out", "children"), Input("go", "n_clicks"), prevent_initial_call=True)
    def quick(n_clicks):
        time.sleep(0.1)
        return "quick done"

    return app


def test_explicit_loading_wins_and_delay_show_spares_fast_callbacks(dash_duo):
    _start(dash_duo, app_explicit_and_delay())
    clicked = _click(dash_duo)
    time.sleep(SLOW + 2.0)

    off, on, quick_, slow_ = (_samples(dash_duo, key, clicked) for key in ("off", "on", "quick", "slow"))
    assert not any(s["busy"] or s["hidden"] for s in off)
    assert off[-1]["text"] == "off done"
    assert all(s["busy"] for s in on)
    assert not any(s["busy"] or s["hidden"] for s in quick_)
    assert quick_[-1]["text"] == "quick done"
    assert any(s["busy"] for s in slow_)
    assert _state(slow_[-1]) == {"busy": False, "hidden": 0, "text": "slow done"}
    assert _console_errors(dash_duo) == []


def app_target_components() -> Dash:
    def box(key, targets):
        return dlc.ascii_reveal.Reveal(
            [html.Div("a", id=f"{key}-a"), html.Div("b", id=f"{key}-b")], id=key, target_components=targets)

    app = make_app([
        html.Button("a", id="go-a"), html.Button("b", id="go-b"),
        box("named", {"named-a": "children"}),
        box("any", {"any-a": "*"}),
        box("listed", {"listed-a": ["title", "children"]}),
        box("other-prop", {"other-prop-a": "title"}),
    ])
    keys = ("named", "any", "listed", "other-prop")

    @app.callback([Output(f"{k}-a", "children") for k in keys], Input("go-a", "n_clicks"),
                  prevent_initial_call=True)
    def load_a(n_clicks):
        time.sleep(SLOW)
        return ["a done"] * len(keys)

    @app.callback([Output(f"{k}-b", "children") for k in keys], Input("go-b", "n_clicks"),
                  prevent_initial_call=True)
    def load_b(n_clicks):
        time.sleep(SLOW)
        return ["b done"] * len(keys)

    return app


def test_target_components_narrows_what_counts(dash_duo):
    """The same rule as dcc.Loading's target_components: an id maps to one
    property, a list of them, or "*"."""
    _start(dash_duo, app_target_components())

    clicked = _click(dash_duo, "#go-b")  # nobody targets the -b divs
    time.sleep(SLOW + 1.0)
    for key in ("named", "any", "listed", "other-prop"):
        samples = _samples(dash_duo, key, clicked)
        assert not any(s["busy"] for s in samples), key
        assert "b done" in samples[-1]["text"]

    clicked = _click(dash_duo, "#go-a")
    time.sleep(SLOW + 2.0)
    for key in ("named", "any", "listed"):
        samples = _samples(dash_duo, key, clicked)
        assert any(s["busy"] for s in samples), key
        assert any("a done" in s["text"] and s["hidden"] for s in samples), key
        assert not samples[-1]["busy"] and not samples[-1]["hidden"]
    # Targets -a, but its title, and the callback writes children.
    assert not any(s["busy"] for s in _samples(dash_duo, "other-prop", clicked))
    assert _console_errors(dash_duo) == []


def app_target_pattern_ids() -> Dash:
    cells = [html.Div(f"cell {i}", id={"type": "cell", "index": i}) for i in (0, 1)]
    app = make_app([
        *[html.Button(f"load {i}", id={"type": "go", "index": i}, className=f"go-{i}") for i in (0, 1)],
        # A dict id is named as Dash writes it: keys sorted, no spaces.
        dlc.ascii_reveal.Reveal(cells, id="pattern", target_components={'{"index":1,"type":"cell"}': "children"}),
    ])

    @app.callback(Output({"type": "cell", "index": MATCH}, "children"),
                  Input({"type": "go", "index": MATCH}, "n_clicks"), prevent_initial_call=True)
    def load(n_clicks):
        time.sleep(SLOW)
        return "cell done"

    return app


def test_target_components_takes_pattern_matching_ids(dash_duo):
    _start(dash_duo, app_target_pattern_ids())

    clicked = _click(dash_duo, ".go-0")  # the cell nobody targets
    time.sleep(SLOW + 1.0)
    samples = _samples(dash_duo, "pattern", clicked)
    assert samples[-1]["text"] == "cell donecell 1"
    assert not any(s["busy"] for s in samples)

    clicked = _click(dash_duo, ".go-1")
    time.sleep(SLOW + 2.0)
    samples = _samples(dash_duo, "pattern", clicked)
    assert _flips(dash_duo, "pattern", clicked) == [True, False]
    assert _state(samples[-1]) == {"busy": False, "hidden": 0, "text": "cell donecell done"}
    assert _console_errors(dash_duo) == []


def _assert_one_load(samples, final, stale):
    """From the first busy sample to the final content: busy throughout, the
    stale and intermediate content never readable, then one decode."""
    first = next(i for i, s in enumerate(samples) if s["busy"])
    landed = next(i for i, s in enumerate(samples) if final in s["text"])
    gap = [s for s in samples[first:landed] if not s["busy"]]
    assert not gap, f"loading dropped for {len(gap)} samples before the final content"
    # Text is hidden from the first frame of the scramble; anything on the
    # page after that and before the final decode must be hidden too.
    settled = next(i for i, s in enumerate(samples) if i > first and s["hidden"])
    shown = [s for s in samples[settled:landed] if stale and stale in s["text"] and not s["hidden"]]
    assert not shown, f"{stale!r} was readable while loading"
    assert samples[landed]["hidden"], "the final content was not decoded"
    assert _state(samples[-1]) == {"busy": False, "hidden": 0, "text": samples[-1]["text"]}
    assert final in samples[-1]["text"]


def app_chained() -> Dash:
    app = make_app([
        html.Button("load", id="go"),
        dlc.ascii_reveal.Reveal(
            [html.Div(html.P("first: old"), id="first"), html.Div(html.P("second: old"), id="second")],
            id="chain"),
    ])

    @app.callback(Output("first", "children"), Input("go", "n_clicks"), prevent_initial_call=True)
    def first(n_clicks):
        time.sleep(0.6)
        # Not the paragraph it replaces: elements the scramble out never saw.
        return html.Ul([html.Li("first: halfway"), html.Li("and more")])

    @app.callback(Output("second", "children"), Input("first", "children"), prevent_initial_call=True)
    def second(_first):
        time.sleep(0.6)
        return html.P("second: final")

    return app


def test_chained_callbacks_are_one_load(dash_duo):
    """The second callback starts when the first one's result lands. Loading
    must not drop in between, and the first result, new elements the scramble
    never saw, must not sit readable under the shimmer until the second ends."""
    _start(dash_duo, app_chained())
    clicked = _click(dash_duo)
    time.sleep(1.2 + 2.0)

    samples = _samples(dash_duo, "chain", clicked)
    _assert_one_load(samples, final="second: final", stale="second: old")
    # On once and off once: no gap between the two callbacks.
    assert _flips(dash_duo, "chain", clicked) == [True, False]
    halfway = [s for s in samples if "first: halfway" in s["text"] and "second: final" not in s["text"]]
    assert halfway, "the first result never landed on its own"
    # The old paragraph and both new list items are hidden while the second runs.
    assert all(s["hidden"] >= 3 for s in halfway), sorted({s["hidden"] for s in halfway})
    assert _console_errors(dash_duo) == []


def app_background(cache_dir) -> Dash:
    app = make_app([
        html.Button("load", id="go"),
        dlc.ascii_reveal.Reveal(html.Div("job: old", id="job"), id="background"),
    ], background_callback_manager=DiskcacheManager(diskcache.Cache(str(cache_dir))))

    @app.callback(Output("job", "children"), Input("go", "n_clicks"), background=True, interval=200,
                  prevent_initial_call=True)
    def job(n_clicks):
        time.sleep(1.5)
        return html.P("job: final")

    return app


def test_background_callback_is_one_load(dash_duo, tmp_path, monkeypatch):
    """A background callback answers at once with a job id and the renderer
    polls for the result. Loading has to span the polls, not the first answer.
    Run through Dash's own DiskcacheManager: the job is a separate process."""
    # The manager starts the job with multiprocess's default method, and
    # forking a process that already runs server and driver threads can leave
    # the child holding a lock nobody will release. Start it clean instead.
    monkeypatch.setattr(multiprocess.context._default_context, "_actual_context",
                        multiprocess.get_context("spawn"))
    _start(dash_duo, app_background(tmp_path))
    clicked = _click(dash_duo)
    time.sleep(1.5 + 2.5)

    samples = _samples(dash_duo, "background", clicked)
    _assert_one_load(samples, final="job: final", stale="job: old")
    assert _flips(dash_duo, "background", clicked) == [True, False]
    busy = [s["t"] for s in samples if s["busy"]]
    assert busy[-1] - busy[0] > 1200, "loading did not last the job"
    assert _console_errors(dash_duo) == []


# ---------------------------------------------------------------------------
# Props, as seen in the browser
# ---------------------------------------------------------------------------

def app_one(reveal_props: dict, seconds: float = 0.6, new: str = "READY 42") -> Dash:
    """One wrapper around text a slow callback rewrites. The text is capitals
    and digits, so the lower-case and box glyphs a preset draws are its own."""
    app = make_app([
        html.Button("load", id="go"),
        dlc.ascii_reveal.Reveal(
            html.Div("WAITING 17", id="out", style={"fontSize": 32, "padding": 24, "width": 420}),
            id="one", **reveal_props),
    ])

    @app.callback(Output("out", "children"), Input("go", "n_clicks"), prevent_initial_call=True)
    def load(n_clicks):
        time.sleep(seconds)
        return f"{new} {n_clicks}"

    return app


# Glyphs only one preset draws (upstream's ramp, scramble and cursor sets).
PRESET_GLYPHS = {
    "decode": set("@%&?"),
    "dither": set("░▒▓"),
    "terminal": set("<>{}[]_;"),
    "blueprint": set("·x"),
}
ACCENT = "#0a6b5c"


@pytest.mark.parametrize("preset", dlc.ascii_reveal.PRESETS)
def test_each_preset_draws_its_own_glyphs(dash_duo, preset):
    _start(dash_duo, app_one({"preset": preset, "style": {"--ascii-accent": ACCENT}}))
    clicked = _click(dash_duo)
    time.sleep(0.6 + 1.5)

    drawn = set(dash_duo.driver.execute_script("return Object.keys(window.ar.glyphs)"))
    assert drawn & PRESET_GLYPHS[preset], f"{preset} drew none of its own glyphs: {sorted(drawn)}"
    for other in set(PRESET_GLYPHS) - {preset}:
        assert not drawn & PRESET_GLYPHS[other], f"{preset} drew {other} glyphs: {sorted(drawn & PRESET_GLYPHS[other])}"
    styles = set(dash_duo.driver.execute_script("return Object.keys(window.ar.styles)"))
    # blueprint inks its glyphs in the accent and terminal its cursor; the
    # other two never touch it.
    assert (ACCENT in styles) == (preset in ("blueprint", "terminal")), styles
    samples = _samples(dash_duo, "one", clicked)
    assert _state(samples[-1]) == {"busy": False, "hidden": 0, "text": "READY 42 1"}
    assert _console_errors(dash_duo) == []


def app_tempo() -> Dash:
    def box(key, **props):
        return dlc.ascii_reveal.Reveal(html.Div("WAITING", id=f"{key}-out"), id=key, shimmer=False, **props)

    keys = ("fast", "cinematic", "half", "double", "native")
    app = make_app([
        html.Button("load", id="go"),
        box("fast"), box("cinematic", duration="cinematic"),
        box("half", rate=0.5), box("double", rate=2.0),
        # A native speed passed with rate wins.
        box("native", rate=0.25, speed=2.0),
    ])

    @app.callback([Output(f"{k}-out", "children") for k in keys], Input("go", "n_clicks"),
                  prevent_initial_call=True)
    def load(n_clicks):
        time.sleep(0.5)
        return ["A LONGER LINE OF NEW TEXT TO DECODE"] * len(keys)

    return app


def test_duration_and_rate_set_how_long_the_decode_runs(dash_duo):
    _start(dash_duo, app_tempo())
    clicked = _click(dash_duo)
    time.sleep(0.5 + 3.5)

    took = {key: _decode_ms(_samples(dash_duo, key, clicked), "NEW TEXT")
            for key in ("fast", "cinematic", "half", "double", "native")}
    assert took["cinematic"] > 1.6 * took["fast"], took
    assert took["half"] > 1.5 * took["fast"], took
    assert took["double"] < 0.75 * took["fast"], took
    assert abs(took["native"] - took["double"]) < 0.35 * took["double"] + 40, took
    assert _console_errors(dash_duo) == []


ORIGIN_BOX = {"position": "absolute", "width": 520, "height": 300}
# Page positions of the four boxes, and of the three marks inside each.
ORIGIN_AT = {"center": (20, 60), "top-left": (600, 60), "xy": (20, 420), "pointer": (600, 420)}
MARKS = {"A": (0, 0), "C": (235, 135), "B": (470, 270)}


def app_origin() -> Dash:
    def box(key, origin):
        left, top = ORIGIN_AT[key]
        return dlc.ascii_reveal.Reveal(
            html.Div(
                [html.Span("OLD", style={"position": "absolute", "left": x, "top": y, "width": 50,
                                         "height": 30, "lineHeight": "30px"},
                           **{"data-mark": f"{key}/{mark}"})
                 for mark, (x, y) in MARKS.items()],
                id=f"{key}-out",
            ),
            id=key, origin=origin, duration="cinematic", shimmer=False,
            style={**ORIGIN_BOX, "left": left, "top": top},
        )

    x, y = ORIGIN_AT["xy"]
    app = make_app([
        html.Button("load", id="go"),
        box("center", "center"), box("top-left", "top-left"),
        # Viewport pixels: the middle of this box's B.
        box("xy", {"x": x + MARKS["B"][0] + 25, "y": y + MARKS["B"][1] + 15}),
        box("pointer", "pointer"),
    ])

    @app.callback([Output(f"{k}-out", "children") for k in ORIGIN_AT], Input("go", "n_clicks"),
                  prevent_initial_call=True)
    def load(n_clicks):
        time.sleep(0.5)
        return [
            [html.Span("NEW", style={"position": "absolute", "left": mx, "top": my, "width": 50,
                                     "height": 30, "lineHeight": "30px"},
                       **{"data-mark": f"{key}/{mark}"})
             for mark, (mx, my) in MARKS.items()]
            for key in ORIGIN_AT
        ]

    return app


def test_origin_is_where_the_wave_starts(dash_duo):
    from selenium.webdriver.common.action_chains import ActionChains

    dash_duo.driver.set_window_size(1300, 1000)
    _start(dash_duo, app_origin())
    # origin="pointer" is the last place the pointer was: park it on that box's A.
    ActionChains(dash_duo.driver).move_to_element(
        dash_duo.find_element('[data-mark="pointer/A"]')).perform()
    clicked = _click(dash_duo)
    time.sleep(0.5 + 3.0)

    order = {}
    for key in ORIGIN_AT:
        revealed = next(s["t"] for s in _samples(dash_duo, key, clicked) if "NEW" in s["text"])
        first = {}
        for at, mark in dash_duo.driver.execute_script("return window.ar.draws"):
            box, name = mark.split("/")
            if box == key and at >= revealed:
                first.setdefault(name, at)
        assert set(first) == set(MARKS), (key, first)
        order[key] = "".join(sorted(first, key=first.get))
    assert order["center"][0] == "C", order
    assert order["top-left"] == "ACB", order
    assert order["xy"] == "BCA", order
    assert order["pointer"] == "ACB", order
    assert _console_errors(dash_duo) == []


def app_selector() -> Dash:
    app = make_app([
        html.Button("load", id="go"),
        dlc.ascii_reveal.Reveal(
            [html.Div("LABEL", id="label"), html.Div("OLD VALUE", id="value", className="live")],
            id="picky", selector=".live"),
    ])

    @app.callback(Output("value", "children"), Input("go", "n_clicks"), prevent_initial_call=True)
    def load(n_clicks):
        time.sleep(SLOW)
        return "NEW VALUE"

    return app


def test_selector_limits_the_effect_to_matching_content(dash_duo):
    _start(dash_duo, app_selector())
    hidden_ids = ("return [...document.querySelectorAll('#picky [data-ar-t]')].map((e) => e.id)")
    clicked = _click(dash_duo)
    seen = set()
    for _ in range(60):
        seen.update(dash_duo.driver.execute_script(hidden_ids))
        time.sleep(0.05)
    assert seen == {"value"}, seen  # the label outside the selector is never scrambled
    samples = _samples(dash_duo, "picky", clicked)
    assert any(s["busy"] for s in samples)
    assert _state(samples[-1]) == {"busy": False, "hidden": 0, "text": "LABELNEW VALUE"}
    assert _console_errors(dash_duo) == []


def app_mount() -> Dash:
    def column(key, left, **props):
        return dlc.ascii_reveal.Reveal(
            html.Div([html.Div(f"{key} section {i}", id=f"{key}-{i}", style={"height": "120vh"})
                      for i in range(3)]),
            id=key, style={"position": "absolute", "left": left, "top": 0, "width": 300}, **props)

    return make_app([
        column("lazy", 0), column("eager", 320, lazy=False), column("still", 640, reveal_on_mount=False),
    ])


def test_mount_reveal_lazy_sections_and_reveal_on_mount(dash_duo):
    dash_duo.driver.set_window_size(1100, 800)
    _start(dash_duo, app_mount(), settle=2.0)
    hidden = "return [...document.querySelectorAll('#' + arguments[0] + ' [data-ar-t]')].map((e) => e.id)"

    # Every wrapper decoded on mount but the one told not to.
    assert any(s["hidden"] for s in _samples(dash_duo, "lazy"))
    assert any(s["hidden"] for s in _samples(dash_duo, "eager"))
    assert not any(s["hidden"] or s["canvases"] for s in _samples(dash_duo, "still"))
    # lazy holds the sections below the fold back until they are scrolled to.
    assert dash_duo.driver.execute_script(hidden, "eager") == []
    assert dash_duo.driver.execute_script(hidden, "lazy") == ["lazy-1", "lazy-2"]

    dash_duo.driver.execute_script("document.getElementById('lazy-1').scrollIntoView()")
    time.sleep(1.5)
    assert dash_duo.driver.execute_script(hidden, "lazy") == ["lazy-2"]
    dash_duo.driver.execute_script("document.getElementById('lazy-2').scrollIntoView()")
    time.sleep(1.5)
    assert dash_duo.driver.execute_script(hidden, "lazy") == []
    assert _console_errors(dash_duo) == []


def app_shimmer() -> Dash:
    app = make_app([
        html.Button("load", id="go"),
        dlc.ascii_reveal.Reveal(html.Div("WAITING", id="on-out"), id="on"),
        dlc.ascii_reveal.Reveal(html.Div("WAITING", id="off-out"), id="off", shimmer=False),
    ])

    @app.callback(Output("on-out", "children"), Output("off-out", "children"),
                  Input("go", "n_clicks"), prevent_initial_call=True)
    def load(n_clicks):
        time.sleep(1.6)
        return "READY", "READY"

    return app


def test_shimmer_false_leaves_the_wait_empty(dash_duo):
    _start(dash_duo, app_shimmer())
    clicked = _click(dash_duo)
    time.sleep(1.6 + 1.5)

    # The wait proper: after the scramble out, before the result.
    def waiting(key):
        return [s for s in _samples(dash_duo, key, clicked + 900) if s["t"] < clicked + 1400]

    assert waiting("on") and all(s["busy"] and s["canvases"] for s in waiting("on"))
    assert waiting("off") and all(s["busy"] and s["hidden"] and not s["canvases"] for s in waiting("off"))
    for key in ("on", "off"):
        assert _state(_samples(dash_duo, key, clicked)[-1]) == {"busy": False, "hidden": 0, "text": "READY"}
    assert _console_errors(dash_duo) == []


def test_reduced_motion_swaps_the_effect_for_a_fade(dash_duo):
    dash_duo.driver.execute_cdp_cmd(
        "Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
    _start(dash_duo, app_one({}, seconds=SLOW))
    assert dash_duo.driver.execute_script("return matchMedia('(prefers-reduced-motion: reduce)').matches")
    clicked = _click(dash_duo)
    time.sleep(SLOW + 1.5)

    samples = _samples(dash_duo, "one", clicked)
    # Still a loading state, with the stale text out of sight...
    assert any(s["busy"] and s["hidden"] for s in samples)
    # ...but nothing is drawn: no scramble, no shimmer, no decode.
    assert not any(s["canvases"] for s in samples)
    assert dash_duo.driver.execute_script("return Object.keys(window.ar.glyphs)") == []
    # The new text fades in instead.
    assert any(s["anims"] and "READY" in s["text"] and not s["hidden"] for s in samples)
    assert _state(samples[-1]) == {"busy": False, "hidden": 0, "text": "READY 42 1"}
    assert _console_errors(dash_duo) == []


@pytest.mark.parametrize("fallback", [True, False])
def test_fallback_gives_up_on_a_device_that_cannot_keep_up(dash_duo, fallback):
    """Upstream watches its own frames: eight over 45ms while it is animating
    and it finishes at once, then fades instead of decoding for the next four
    seconds. fallback=False opts a wrapper out of the watchdog."""
    # No shimmer: it is drawn either way, and the decode's canvases are the tell.
    _start(dash_duo, app_one({"fallback": fallback, "duration": "cinematic", "shimmer": False}, seconds=0.3))
    # 60ms frames through the scramble out and the decode in.
    dash_duo.driver.execute_script("window.jank(40, 60)")
    _click(dash_duo)
    time.sleep(3.0)
    assert dash_duo.find_element("#out").text == "READY 42 1"

    # The page is smooth again; what the next load does is the difference.
    clicked = _click(dash_duo)
    time.sleep(0.3 + 2.5)
    samples = _samples(dash_duo, "one", clicked)
    assert any(s["busy"] for s in samples)
    drew = any(s["canvases"] for s in samples)
    faded = any(s["anims"] for s in samples)
    assert (drew, faded) == ((False, True) if fallback else (True, False)), (drew, faded)
    assert _state(samples[-1]) == {"busy": False, "hidden": 0, "text": "READY 42 2"}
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


def test_gallery_page_fits_a_phone(dash_duo):
    """Nothing on the page may push it wider than a 390px screen: a skeleton
    in a flex row did, through the canvas its shimmer is drawn on."""
    from dash.testing.application_runners import import_app

    dash_duo.start_server(import_app("gallery"))
    driver = dash_duo.driver
    # Headless Chrome keeps a minimum window width, so pin the viewport itself.
    driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                           {"width": 390, "height": 844, "deviceScaleFactor": 1, "mobile": True})
    driver.get(dash_duo.server_url + "/c/ascii_reveal/Reveal")
    dash_duo.wait_for_element("#ar-card h3", timeout=10)
    time.sleep(1.0)  # the skeleton shimmers have measured and drawn
    assert driver.execute_script("return innerWidth") == 390
    assert driver.execute_script("return document.documentElement.scrollWidth") <= 390
    assert _console_errors(dash_duo) == []
