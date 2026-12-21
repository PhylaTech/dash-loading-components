"""The gallery must show each spinner as it really is.

The overview card and the component page both start from
`gallery.default_values`. If one of those differs from what upstream does
with the prop left out, the gallery shows a spinner nobody gets from
`dlc.<family>.<Name>()`, which is how SpinnerDots came to show three dots on
its page and eight in the overview. And the wrappers share one prop list per
family, so a control can be a no-op for one spinner (ClipLoader has no
margin); the gallery must not offer those.

Both checks compare what renders, not markup: react-spinners spreads props it
does not use onto its root as bare attributes, which changes the markup but
not the spinner. Animations are frozen at t=0 first, so two instances compare
equal at the same instant.
"""
import time

import dash
from dash import Dash, html

import gallery
from dash_loading_components.registry import FAMILIES

dash._dash_renderer._set_react_version("19.2.4")

# Serializes the rendered state under every [data-probe] root: geometry,
# painted styles (pseudo-elements included, ldrs draws with them), SMIL
# attributes and text, walking into shadow roots.
RENDERED_STATE = r"""
const freeze = (root) => root.getAnimations().forEach((a) => { a.pause(); a.currentTime = 0; });
freeze(document);
const walk = (n, f) => {
  f(n);
  if (n.shadowRoot) { freeze(n.shadowRoot); [...n.shadowRoot.children].forEach((c) => walk(c, f)); }
  [...n.children].forEach((c) => walk(c, f));
};
document.querySelectorAll('svg').forEach((s) => { if (s.pauseAnimations) { s.pauseAnimations(); s.setCurrentTime(0); } });
const STYLES = ['display', 'visibility', 'opacity', 'color', 'background-color', 'background-image',
  'border-top-width', 'border-top-color', 'border-right-color', 'border-bottom-color',
  'border-left-color', 'border-top-style', 'border-radius', 'box-shadow', 'transform', 'scale',
  'rotate', 'translate', 'transform-origin', 'animation-name', 'animation-duration',
  'animation-delay', 'animation-direction', 'animation-timing-function', 'animation-play-state',
  'fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-opacity', 'stroke-dasharray',
  'stroke-dashoffset', 'stroke-linecap', 'r', 'cx', 'cy', 'x', 'y', 'd', 'filter', 'font-size'];
const SMIL = new Set(['animate', 'animatetransform', 'animatemotion', 'set', 'stop',
  'lineargradient', 'radialgradient']);
const state = (probe) => {
  const pr = probe.getBoundingClientRect();
  const out = [];
  walk(probe, (e) => {
    if (e === probe) return;
    const t = e.tagName.toLowerCase();
    if (t === 'style' || t === 'script') return;
    const c = getComputedStyle(e);
    const r = e.getBoundingClientRect();
    const rect = !(r.width || r.height) ? ''
      : [r.left - pr.left, r.top - pr.top, r.width, r.height].map((v) => Math.round(v * 2) / 2).join(',');
    let s = t + '[' + rect + ']' + STYLES.map((k) => c.getPropertyValue(k)).join('|');
    for (const pe of ['::before', '::after']) {
      const pc = getComputedStyle(e, pe);
      if (pc.content && pc.content !== 'none') {
        s += pe + STYLES.map((k) => pc.getPropertyValue(k)).join('|') + pc.width + pc.height + pc.top + pc.left;
      }
    }
    if (SMIL.has(t)) s += '{' + [...e.attributes].map((a) => a.name + '=' + a.value).sort().join(' ') + '}';
    if (t === 'svg') s += '{' + (e.getAttribute('viewBox') || '') + '}';
    [...e.childNodes].forEach((n) => { if (n.nodeType === 3 && n.textContent.trim()) s += '"' + n.textContent.trim() + '"'; });
    out.push(s);
  });
  // React useId values differ per instance and surface in url(#id) fills,
  // and flicker-dot folds them into keyframe names (fkr9_0101...).
  return out.join('\n').replace(/«r[0-9a-z]+»|_r_[0-9a-z]+_|:r[0-9a-z]+:|\bfkr[0-9a-z]+(?=_)/g, '');
};
return Object.fromEntries([...document.querySelectorAll('[data-probe]')].map((e) => [e.dataset.probe, state(e)]));
"""

# react-spinners' GridLoader draws random delays; pin them so two renders agree.
SEEDED = "<head><script>Math.random = () => 0.5</script>"

# m3, loadersz, thinking_orbs and robot_heads draw on a canvas from requestAnimationFrame,
# so there is no DOM state to compare. agent_orbs is SVG, but it rewrites every
# dot's attributes from requestAnimationFrame, so two instances compared at
# different instants never match. All but m3 can be frozen, so they have
# their own frame checks below; m3 cannot.
UNINSPECTABLE_FAMILIES = {"m3", "loadersz", "thinking_orbs", "ai_spinner", "robot_heads", "agent_orbs"}

# Props that change behaviour but not a frame: an accessible name, and a class
# that only does something once the page defines it.
NOT_VISUAL = {"aria_label", "className", "label"}


def _spinners():
    for family, _label, items in FAMILIES:
        for name, component in items:
            props = gallery.configurable_props(family, name, component)
            yield family, name, component, props, gallery.default_values(family, name, props)


def _render(dash_duo, probes):
    app = Dash(__name__)
    app.index_string = app.index_string.replace("<head>", SEEDED, 1)
    app.layout = html.Div([html.Div(node, **{"data-probe": key}) for key, node in probes])
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe]")
    # Serializing every probe resolves ~45 computed styles per element, and
    # gridora alone contributes 133 variants times a 40-option control surface,
    # so this runs well past Selenium's 30 second default for one script.
    dash_duo.driver.set_script_timeout(600)
    dash_duo.driver.execute_script("return new Promise((r) => setTimeout(r, 1500));")
    return dash_duo.driver.execute_script(RENDERED_STATE)


def test_page_defaults_render_like_upstream(dash_duo):
    probes = []
    for family, name, component, _props, values in _spinners():
        if family in UNINSPECTABLE_FAMILIES:
            continue
        explicit = {k: v for k, v in values.items() if v not in ("", None)}
        bare = {k: v for k, v in values.items() if k in gallery.ALWAYS_SENT}
        probes.append((f"{family}/{name}/gallery", gallery.instantiate(family, name, explicit)))
        probes.append((f"{family}/{name}/upstream", component(**bare)))
    state = _render(dash_duo, probes)

    drift = [
        key.rsplit("/", 1)[0]
        for key in state
        if key.endswith("/gallery") and state[key] != state[key.replace("/gallery", "/upstream")]
    ]
    assert not drift, (
        f"gallery defaults render differently from upstream for {drift}; "
        "correct them in gallery.UPSTREAM_DEFAULTS"
    )


def _as_list(options):
    return options if isinstance(options, list) else [options]


def _changed(family, name, prop, value):
    spec = gallery.prop_spec(family, prop, name) or {"kind": "text"}
    if prop == "size":
        return "large" if family == "indicators" else 96
    if prop in ("color", "secondary_color", "text_color", "container_color", "trim_color", "screen_color"):
        return "#123456"
    if prop == "className":
        return "opacity-40"
    kind = spec["kind"]
    if kind == "slider":
        return spec["min"] if value != spec["min"] else spec["max"]
    if kind == "bool":
        return not value
    if kind in ("enum", "dropdown"):
        return [o for o in spec["options"] if o != value]
    return "Loading"


def test_every_control_changes_the_spinner(dash_duo):
    probes = []
    for family, name, _component, props, values in _spinners():
        if family in UNINSPECTABLE_FAMILIES:
            continue
        # A label color only shows once there is a label.
        base = {**values, **({"text": "Loading"} if "text_color" in props else {})}
        probes.append((f"{family}/{name}/-", gallery.instantiate(
            family, name, gallery.sent_values(family, name, base))))
        for prop in props:
            if prop in NOT_VISUAL or prop == "text" and "text_color" in props:
                continue
            # A choice is live if any option renders differently: an easing
            # control whose first option is the spinner's own curve still works.
            options = _changed(family, name, prop, values[prop])
            for i, option in enumerate(options if isinstance(options, list) else [options]):
                changed = {**base, prop: option}
                probes.append((f"{family}/{name}/{prop}#{i}", gallery.instantiate(
                    family, name, gallery.sent_values(family, name, changed))))
    state = _render(dash_duo, probes)

    live, tried = set(), set()
    for key, rendered in state.items():
        if key.endswith("/-"):
            continue
        control, spinner = key.split("#")[0], key.rsplit("/", 1)[0]
        tried.add(control)
        if rendered != state[spinner + "/-"]:
            live.add(control)
    dead = sorted(tried - live)
    assert not dead, f"controls that change nothing: {dead}; list them in gallery.IGNORED_PROPS"


# A paused loadersz canvas holds one frame, but which frame is read off the
# wall clock when it is drawn, so pin the clock (and any randomness) first.
FROZEN_CLOCK = "<head><script>Math.random = () => 0.5; performance.now = () => 1000</script>"

CANVAS_PIXELS = """
// The bitmap and the box it is shown in: thinking_orbs scales one design to many sizes.
// agent_orbs draws SVG, so its frame is the markup of the dots.
return Object.fromEntries([...document.querySelectorAll('[data-probe]')].map((e) => {
  const c = e.querySelector('canvas') || e.querySelector('svg');
  const r = c.getBoundingClientRect();
  // An SVG draws in currentColor, so its frame includes the color it resolves to.
  const ink = c.toDataURL ? c.toDataURL() : c.innerHTML + getComputedStyle(c.firstElementChild).fill;
  return [e.dataset.probe, ink + '@' + r.width + 'x' + r.height];
}));
"""

LOADERSZ_SAMPLE = ["working", "searching", "heatmapping", "orbiting", "sankeying"]


def _settled_frames(dash_duo, expected, timeout=30.0):
    """Every probe's frame, once all of them have drawn and stopped changing.

    A probe draws in an effect after it mounts, then again once its theme and
    reduced-motion queries resolve. That is over in milliseconds on an idle
    machine and takes as long as it takes on a busy one, so wait for it to be
    over rather than for a fixed time: two reads 200ms apart that agree.
    """
    drawn = "return [...document.querySelectorAll('[data-probe]')].filter((e) => e.querySelector('canvas, svg')).length"
    deadline = time.time() + timeout
    previous = None
    while time.time() < deadline:
        if dash_duo.driver.execute_script(drawn) == expected:
            pixels = dash_duo.driver.execute_script(CANVAS_PIXELS)
            if pixels == previous:
                return pixels
            previous = pixels
        time.sleep(0.2)
    raise AssertionError(f"the {expected} probes never settled on a frame")


def _check_canvas_controls(dash_duo, family, sample, skip, clear=()):
    """Offer each control on a paused canvas and compare pixels with the page default.

    A paused canvas holds one frame, so any control that moves it is live. The
    clock is frozen, which also makes a tempo change show up as a different frame.
    """

    def frame(name, values):
        sent = gallery.sent_values(family, name, values)
        return gallery.instantiate(family, name, {**sent, "playing": False})

    probes = []
    offered = set()
    for name in sample:
        component = gallery.COMPONENT_LOOKUP[(family, name)]
        props = gallery.configurable_props(family, name, component)
        values = {**gallery.default_values(family, name, props), **{p: "" for p in clear}}
        probes += [(f"{name}/-", frame(name, values)), (f"{name}/=", frame(name, values))]
        for prop in props:
            if prop in NOT_VISUAL | skip:
                continue
            for i, option in enumerate(_as_list(_changed(family, name, prop, values[prop]))):
                probes.append((f"{name}/{prop}#{i}", frame(name, {**values, prop: option})))
    app = Dash(__name__)
    app.index_string = app.index_string.replace("<head>", FROZEN_CLOCK, 1)
    app.layout = html.Div([html.Div(node, **{"data-probe": key}) for key, node in probes])
    dash_duo.start_server(app)
    dash_duo.wait_for_element("[data-probe]")
    pixels = _settled_frames(dash_duo, len(probes))

    for name in sample:
        assert pixels[f"{name}/-"] == pixels[f"{name}/="], f"{name}: a paused frame is not repeatable"
    tried = {key.split("#")[0] for key in pixels if "#" in key}
    live = {key.split("#")[0] for key, px in pixels.items()
            if "#" in key and px != pixels[key.split("/")[0] + "/-"]}
    assert not tried - live, f"controls that change nothing: {sorted(tried - live)}"
    offered = {key.split("/")[1].split("#")[0] for key in tried}
    return offered


def test_every_loadersz_control_changes_the_canvas(dash_duo):
    """The color is cleared first: it overrides hue and theme, which is why
    the page lets you clear it. rate and playing are checked in
    test_contract.py, and a paused frame does not move with the tempo.
    force_motion only matters to a visitor who asked for reduced motion."""
    offered = _check_canvas_controls(
        dash_duo, "loadersz", LOADERSZ_SAMPLE, {"rate", "playing", "force_motion"}, clear=("color",))
    assert {"size", "color", "density", "particle_radius", "theme", "hue"} <= offered, offered


THINKING_ORBS_SAMPLE = ["working", "searching", "solving", "breathing", "shaping"]


def test_every_thinking_orbs_control_changes_the_canvas(dash_duo):
    """Every control the page offers moves a paused frame. rate counts: the
    frame drawn is the clock times the speed. playing is checked in
    test_contract.py."""
    offered = _check_canvas_controls(dash_duo, "thinking_orbs", THINKING_ORBS_SAMPLE, {"playing"})
    assert {"size", "color", "rate", "theme", "dots", "dot_size"} <= offered, offered


AI_SPINNER_SAMPLE = ["matrix", "galaxy", "pulse", "bloom", "radar"]


def test_every_ai_spinner_control_changes_the_canvas(dash_duo):
    """Every control the page offers moves a paused frame, state included.
    playing is checked in test_contract.py."""
    offered = _check_canvas_controls(dash_duo, "ai_spinner", AI_SPINNER_SAMPLE, {"playing"})
    assert {"state", "size", "color", "rate", "theme"} <= offered, offered


ROBOT_HEADS_SAMPLE = ["idle", "thinking", "happy", "error"]


def test_every_robot_heads_control_changes_the_canvas(dash_duo):
    """Every control the page offers moves a paused frame, except three that
    upstream's static paused pose cannot show: interactive acts on pointer
    events, and rate and seed only shape how a live head moves (rate is checked
    in test_contract.py)."""
    offered = _check_canvas_controls(
        dash_duo, "robot_heads", ROBOT_HEADS_SAMPLE, {"playing", "interactive", "rate", "seed"})
    assert {"shape", "size", "color", "trim_color", "screen_color", "antenna",
            "floor_shadow"} <= offered, offered


AGENT_ORBS_SAMPLE = ["working", "searching", "using", "compacting", "background"]


def test_every_agent_orbs_control_changes_the_frame(dash_duo):
    """Every control the page offers moves a paused frame of the SVG, on a
    sample of states (variant and direction only exist where they act). A
    pinned clock holds one frame, which a tempo cannot move (upstream's own
    clock starts at mount), so rate and playing are checked in
    test_agent_orbs.py instead."""
    offered = _check_canvas_controls(dash_duo, "agent_orbs", AGENT_ORBS_SAMPLE, {"playing", "rate"})
    assert {"size", "color", "variant", "shape", "render", "density", "dot_size", "tilt",
            "direction"} <= offered, offered
