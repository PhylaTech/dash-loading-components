# dash-loading-components (`dlc`)

Loading indicators for [Plotly Dash](https://dash.plotly.com), wrapping eighteen
React loading libraries, plus a family of our own, as one install. 616 components under stable namespaces,
with a common factory over the top so you can switch families without
relearning each one's props.

Browse them all in the live gallery: **<https://dash-loading-components.phylatech.com>**

```bash
pip install dash-loading-components
```

## One contract, every component

```python
import dash_loading_components as dlc

dlc.loading_dev.Dual(size=48, color="#f97316", rate=1.5)
dlc.premium.OrbitRings(size=48, color="#f97316", ring_count=4, playing=False)
dlc.ldrs.Ring(size=48, color="#f97316", stroke=5)
```

Every component takes the same four props with the same meaning:

| prop | meaning |
|---|---|
| `size` | pixels (`react-loading-indicators` takes its own `"small"` / `"medium"` / `"large"` tokens) |
| `color` | any CSS color |
| `rate` | relative tempo: `1.0` is this spinner's own tempo, `2.0` twice as fast. Unset keeps the upstream tempo |
| `playing` | `False` pauses the animation |

Each library's own props are there too, in snake_case, in the library's own
units: `dlc.loading_dev.Arc(duration=1600, easing="stacked")`,
`dlc.spinners.ClipLoader(speed_multiplier=2)`. A native tempo or pause prop
passed alongside `rate` or `playing` wins.

Need a loading overlay? Use Dash's own:

```python
dcc.Loading(children, custom_spinner=dlc.ldrs.Ring(size=48))
```

Or skip the spinner and let the content itself scramble and decode: see
[Loading wrapper](#loading-wrapper).

Discover what is available at runtime:

```python
dlc.list_libraries()          # ['loading_dev', 'ldrs', 'spinners', ..., 'gridora', 'loadersz', 'thinking_orbs', 'ai_spinner', 'robot_heads', 'withicons', 'agent_orbs', 'lab']
dlc.list_spinners("ldrs")     # ['Ring', 'Helix', 'DotPulse', ...]
dlc.list_spinners("loadersz") # ['working', 'searching', 'connecting', ...]
```

## Requirements

**React ≥19 and Dash ≥4.5**, both hard requirements. The `loading_dev` family
needs React 19, and this package will not claim Dash 4.4 / React 18
compatibility.

Dash 4.5 is on PyPI, so the dependency is `dash>=4.5.0`.

## Families

| Namespace | Upstream | Components |
|-----------|----------|-----------:|
| `loading_dev` | [loading-dev](https://www.npmjs.com/package/loading-dev) | 29 |
| `premium` | [premium-react-loaders](https://www.npmjs.com/package/premium-react-loaders) | 15 |
| `ldrs` | [ldrs](https://www.npmjs.com/package/ldrs) | 12 |
| `spinners` | [react-spinners](https://www.npmjs.com/package/react-spinners) | 12 |
| `indicators` | [react-loading-indicators](https://www.npmjs.com/package/react-loading-indicators) | 11 |
| `loader_spinner` | [react-loader-spinner](https://www.npmjs.com/package/react-loader-spinner) | 10 |
| `spinners_react` | [spinners-react](https://www.npmjs.com/package/spinners-react) | 9 |
| `epic` | [react-epic-spinners](https://www.npmjs.com/package/react-epic-spinners) | 8 |
| `m3` | [@alerix/m3-loading-indicator](https://www.npmjs.com/package/@alerix/m3-loading-indicator) | 1 |
| `flicker` | [flicker-dot](https://www.npmjs.com/package/flicker-dot) | 63 |
| `gridora` | [gridora](https://www.npmjs.com/package/gridora) | 133 |
| `loadersz` | [loadersz](https://www.npmjs.com/package/loadersz) | 160 |
| `thinking_orbs` | [thinking-orbs](https://www.npmjs.com/package/thinking-orbs) | 9 |
| `ai_spinner` | [@x-mesh/ai-spinner](https://www.npmjs.com/package/@x-mesh/ai-spinner) | 72 |
| `robot_heads` | [robot-heads](https://www.npmjs.com/package/robot-heads) | 9 |
| `withicons` | [@withicons/loaders](https://www.npmjs.com/package/@withicons/loaders) | 50 |
| `agent_orbs` | [@yogesharc/thinking-orbs](https://www.npmjs.com/package/@yogesharc/thinking-orbs) | 9 |
| `lab` | PhylaTech originals (SVG, no upstream package) | 2 |
| `ascii_reveal` | [ascii-reveal](https://www.npmjs.com/package/ascii-reveal) | 2 |

## Flip-dot presets

flicker-dot is a player: it animates whatever 7x7 frames it is given. `dlc.flicker`
ships 63 original presets for it, drawn by PhylaTech and MIT licensed with this
package, in six sets: Field (the naturalist set: `Mycelium`, `Diatom`,
`Cladogram`, `Chromatogram`, `HplcTrace`, `WellPlate`, `MassSpec`, `TestTube`, `Jellyfish`, ...), Data
(`Scatter`, `Histogram`, `LineChart`, `PieChart`, `Heatmap`, `Database`),
Everyday (`Cart`, `Upload`, `Download`, `Mail`, `Wifi`, `Heart`, `Lock`, ...),
Board (flip-dot panel classics), Geometry, and Solids (the five Platonic
solids). Each is the player with its frames filled in:

```python
dlc.flicker.Mycelium(size=48, color="#f97316")
dlc.flicker.Helix(size=48, variant="5x5", off_color="#e5e5e5", off_opacity=1)
```

To play frames of your own, give `dlc.flicker.Spinner` a list of frames. A frame
is 7 strings of 7 characters, `#` lit and `.` dark (or upstream's 49 booleans,
or 7 lists of 7):

```python
blink = ["...#...", "..###..", ".#####.", "#######", ".#####.", "..###..", "...#..."]
dlc.flicker.Spinner(grids=[blink, [row.replace("#", ".") for row in blink]])
```

`dlc.flicker.PRESETS` holds every preset's frames, a starting point for your own.
`rotate` (0, 90, 180 or 270, clockwise) and `mirror` orient any preset, so
`dlc.flicker.Cladogram(rotate=90)` grows left to right. `variant` picks the grid: `"7x7"`, its inner `"5x5"` (bigger dots) or `"9x9"`,
the 7x7 padded with a ring of unlit dots (smaller dots at the same size).
Lit dots are `color` at `on_opacity` (default `1`). Unlit dots are `off_color`
(default: `color`) at `off_opacity` (default `0.16`)
rather than upstream's fixed light grey, so one `color` reads on light and dark
pages; `off_opacity=0` shows only the lit dots.

## Grid-dot loaders

gridora ships 133 motion variants of grid-dot animations plus a bitmap-font text
component. `dlc.gridora.GridLoader` renders any motion variant; `dlc.gridora.Text`
renders text using gridora's built-in glyph font.

```python
dlc.gridora.GridLoader(variant="orbit", color="#f97316", rate=1.5)
dlc.gridora.Text(text="LOAD", color="#f97316", effect="bounce")
```

**`size` is overall px, not cell size.** Upstream `size` is an alias for `cellSize`
(the individual cell), which would make a 3×3 grid 12 px wide. When you set the
common `size`, `dlc.gridora` derives the cell size from the grid geometry. Pass
`cell_size` explicitly if you need direct control. The upstream `speed` prop is
cycle duration in seconds (higher = slower), not a multiplier; `rate` translates:
`speed = 1 / rate`.

## Canvas loaders

loadersz ships 160 canvas loaders as a Web Component, from product states
(`working`, `searching`) to chart-shaped ones (`heatmapping`, `sankeying`,
`treemapping`). `dlc.loadersz.Loader` renders any of them; the state is a prop,
so there is no `dlc.loadersz.working`.

```python
dlc.loadersz.Loader(state="heatmapping", size=96, color="#f97316")
dlc.loadersz.Loader(state="working", hue=200, density=1.5)
```

`color` paints every particle itself and wins over `hue` and `theme`. Leave it
off to get loadersz's own palette (grey, or a loader's own tones), tinted by
`hue` (0 to 360) and drawn for a light or dark page by `theme` (`"auto"`
follows the operating system, not the page).

## Agent status orbs

thinking-orbs draws nine states an AI or agent can be in as dotted spheres on a
plain 2D canvas: `working`, `searching`, `solving`, `listening`, `connecting`,
`weaving`, `composing`, `breathing` and `shaping`. `dlc.thinking_orbs.Orb`
renders any of them; the state is a prop, so there is no
`dlc.thinking_orbs.working`.

```python
dlc.thinking_orbs.Orb(state="searching")
dlc.thinking_orbs.Orb(state="solving", size=20, color="#f97316", rate=1.5)
```

- **`size` is any pixel size, drawn from one of three designs.** Upstream hand-tunes
  the orb at 64 (chat avatar), 32 and 20 (inline text) with separate dot counts,
  dot sizes and speeds, and fails on any other size. `dlc` draws the nearest design
  (by ratio) and scales the canvas to `size`: 48 is the 64 design a little smaller,
  24 the 20 design a little larger. Sizes above 64 upscale the 64 design and soften.
  Upstream documents 64 and 20; its 32 is interpolated from them and has had no tuning
  pass of its own. `size` defaults to 64.
- **`color` tints the ink; leave it off for monochrome.** Upstream's stock ink is
  grey, light on dark pages and dark on light ones. `color` takes `#rgb`, `#rrggbb`
  or `rgb(r, g, b)` only (any other CSS color syntax is ignored, so `"orange"`
  keeps the grey) and keeps the orb's depth shading on the tint.
- **`theme="auto"` follows the page.** Upstream resolves auto from an ancestor
  `data-theme` attribute or `dark` / `light` class, else the operating system.
  Mantine sets neither, so `dlc` mirrors `data-mantine-color-scheme` from `<html>`
  onto the orb while that attribute is present: in a `dash-mantine-components` app
  the orbs follow its color scheme toggle live. Pin `theme="dark"` or `"light"` for
  a fixed ink.
- `dots` and `dot_size` are upstream's density and dot radius multipliers (1 is the
  tuned look). `rate` is upstream's `speed`, a multiplier on each state's own tempo,
  and `playing=False` freezes the frame (upstream `paused`). The orb pauses by itself
  while offscreen or in a hidden tab and draws one still frame under
  `prefers-reduced-motion`.

## AI spinner style sets

@x-mesh/ai-spinner draws the same nine states as the orbs above (`working`,
`searching`, `solving`, `listening`, `connecting`, `weaving`, `composing`,
`breathing`, `shaping`) in 72 canvas styles. `dlc.ai_spinner.Spinner` renders
one; the style is the `set` prop and the state is `state`, so a callback can
switch `searching` to `composing` live.

```python
dlc.ai_spinner.Spinner(set="galaxy", state="searching")
dlc.ai_spinner.Spinner(set="bloom", state="composing", size=32, color="#417add", rate=1.5)
```

- **`set`** is one of `dlc.ai_spinner.SET_NAMES` (`"aura"`, `"galaxy"`, `"pulse"`,
  ...), default `"matrix"`. Through `dlc.Loading` each set is a spinner name:
  `dlc.list_spinners("ai_spinner")`.
- **`size` is any pixel size**, default 64. Below 32 each set switches to its own
  coarser compact design rather than shrinking the large one.
- **`color` is any CSS color.** Without it `theme="auto"` inks with the page's CSS
  `color`, so the spinner follows light and dark pages; `"light"` and `"dark"` pin it.
- `rate` is upstream's `speed`, `playing=False` freezes the frame (upstream
  `paused`) and `start_at` picks the time in seconds shown while frozen. It draws
  nothing offscreen and one still frame under `prefers-reduced-motion`.
- All 72 sets are in the one bundle (about 170 kB minified, 57 kB gzipped more than
  without), so there is nothing to load per set.

## Agent status robots

robot-heads draws a glossy TV-headed robot on a plain 2D canvas whose LED face shows
what an agent is doing. `dlc.robot_heads.RobotHead` takes one of four `shape` values
(`rectangle`, `square`, `circle`, `hexagon`) and one of nine `state` values (`idle`,
`thinking`, `searching`, `listening`, `speaking`, `working`, `happy`, `error`,
`sleeping`). Changing `state` from a callback plays a short glitch and cross-fade.

```python
dlc.robot_heads.RobotHead(state="thinking")
dlc.robot_heads.RobotHead(state="happy", shape="hexagon", color="#16a34a", rate=1.5)
```

- **The head draws past its `size` box.** Hops, the antenna glow and the floor shadow
  reach outside it without taking part in layout, so leave headroom around the
  component and avoid an `overflow: hidden` parent that hugs it. `size` defaults to 160.
- `color` is the shell, `trim_color` the ears and antenna collar, `screen_color` the
  LEDs; leave them off for upstream's blue, steel and cool white.
- `interactive` (default on) follows the pointer and hops and spins on click; turn it
  off for a status light that should sit still. `antenna=False` and
  `floor_shadow=False` trim the extras for small sizes; `seed` (0 to 1) offsets blinks
  so a row of heads does not move in unison.
- `rate` is upstream's `speed` and `playing=False` freezes the frame (upstream
  `paused`). It honours `prefers-reduced-motion`.
- The state names `thinking`, `searching`, `working` and `listening` also exist in
  `thinking_orbs` and `loadersz`; always address them through the family
  (`dlc.robot_heads.RobotHead(state=...)`).

## Illustrated loaders

@withicons/loaders draws 50 small pictures in motion (`coffee`, `rocket`,
`newton-cradle`, `diya`, `gears`...) as inline SVG animated with CSS.
`dlc.withicons.Loader` renders any of them; the name is a prop, so there is no
`dlc.withicons.coffee`. `spinner`, `ripple`, `orbit` and `dots-wave` also exist
in other families, so qualify them as `dlc.withicons`.

```python
dlc.withicons.Loader(name="coffee", variant="duo", size=64)
dlc.withicons.Morph(items=["loader:spinner", "check-circle"], effect="zoom")
```

- **Four of upstream's 34 art styles.** Each extra style is about 0.3 to 0.4 MB of
  SVG in the bundle (upstream's whole `dist` is 83 MB), so `variant` offers `line`
  (default), `duo`, `sketch` and `pixel`.
- `rate` is upstream's `speed` (a multiplier), `playing=False` freezes it (upstream
  `paused`), and `color` is the ink (unset keeps `currentColor`).
- **`Morph` needs the network for plain icon names.** `items=["file", "cloud-upload"]`
  fetches those icons from cdn.jsdelivr.net when it renders; `"loader:<name>"` items
  use the bundled loaders and work offline. Upstream's `done()` completion call is
  not wrapped.
## SVG agent orbs

`dlc.agent_orbs.Orb` wraps [@yogesharc/thinking-orbs](https://thinkingorbs.com),
which is unrelated to the `thinking-orbs` package behind `dlc.thinking_orbs` despite the name. It draws
nine agent states as SVG dots in the page's text color at any pixel size:
`idle`, `working`, `reasoning`, `searching`, `background`, `using`, `retrying`,
`compacting` and `waiting`.

```python
dlc.agent_orbs.Orb(state="reasoning", size=32)
dlc.agent_orbs.Orb(state="using", variant="scroll", direction="down", color="#f97316")
dlc.agent_orbs.Orb(state="working", shape="cube", render="halftone", rate=1.5)
```

- `variant` picks a look of the state (`using` has `tap`, `scroll`, `type`, `zoom`,
  `snap` and `record`; `compacting` has `squeeze` and `fuse`; most others have one).
- `shape` (`sphere`, `cube`, `octahedron`, `tetrahedron`, `torus`) and `render`
  (`circles`, `dashes`, `squares`, `crosses`, `mesh`, `halftone`, `lines`,
  `verticalLines`) are strings here, mapped to upstream's objects. Not every state
  suits every shape or render; the gallery offers only combinations it has tested.
- `color` is any CSS color and unset inherits the text color. `size` defaults to
  upstream's 20. `density`, `dot_size`, `tilt` and `direction` pass through;
  `rate` is upstream's `speed` and `playing=False` its `paused`.

Every component is also exported prefixed at the top level
(`dlc.LoadingDevArc`, `dlc.LdrsRing`) for Dash callbacks that want a flat name.

Version pins, SPDX licenses, upstream URLs and React peers:
[docs/UPSTREAM-INVENTORY.md](docs/UPSTREAM-INVENTORY.md). Attribution:
[NOTICE](NOTICE).

## Lab spinners

`dlc.lab` is PhylaTech's own: SVG drawings animated with plain CSS, wrapping no
upstream package. `dlc.lab.HplcTrace` is the detector trace of an HPLC or UPLC
run, as the instrument feeding a mass spectrometer draws it: a pen sweeps the
baseline across retention time, compounds elute as peaks of their own height,
and each apex is marked as it passes. `dlc.lab.WellPlate` is a 96-well
microplate (8 rows by 12 columns, A1 corner cut off) that a pipette fills well
by well, then empties in the same order. (`dlc.flicker.HplcTrace` and
`dlc.flicker.WellPlate` are the 7x7 dot-matrix takes on the same two.)

```python
dlc.lab.HplcTrace(size=96, color="#f97316")
dlc.lab.WellPlate(size=96, rate=1.5)
```

Both take `size` (the width in pixels), `color`, `on_opacity`, `rate` and
`playing`; `WellPlate` also takes `off_color` and `off_opacity` for its empty wells.

## Loading wrapper

`dlc.ascii_reveal` is not a spinner. `Reveal` wraps part of a layout, and while
it loads the text, images, canvases and videos inside scramble into ASCII
glyphs, a glyph shimmer runs where the data will land, then the new content
decodes into place. The effect is one canvas above the real content, so nothing
shifts and screen readers keep reading the real text; reduced motion turns it
into a short fade. `Skeleton` is a placeholder drawn in the same glyphs.

```python
import time

import dash_loading_components as dlc
from dash import Input, Output, callback, html

layout = [
    html.Button("Load", id="load"),
    dlc.ascii_reveal.Reveal(
        html.Div(dlc.ascii_reveal.Skeleton(lines=3), id="report"),
        preset="decode",
    ),
]


@callback(Output("report", "children"), Input("load", "n_clicks"))
def report(n_clicks):
    time.sleep(1)  # the slow part
    return html.P(f"Loaded {n_clicks or 0} times.")
```

- **It follows Dash on its own.** With `loading` unset, a `Reveal` is loading
  while a callback is updating any component inside it, or its own `children`:
  the rule `dcc.Loading` uses, so it goes where `dcc.Loading` would.
  `target_components` narrows that to the ids and properties you name, as it
  does for `dcc.Loading`. Set `loading=True` or `False` to drive it yourself.
  `delay_show` (milliseconds) keeps a fast callback from scrambling anything.
- **One load is one scramble and one decode.** Loading runs from the moment a
  callback is asked for until its result is on the page, so it holds across a
  chain of callbacks and through a background callback's polling, and what the
  first callback of a chain returns stays hidden until the last one lands.
  Clientside callbacks do not count: they answer within the frame.
- `preset` is `"decode"` (default), `"dither"`, `"terminal"` or `"blueprint"`;
  `duration` is `"fast"` (readable about 400 ms after the data lands) or
  `"cinematic"`. `mascot` swaps the shimmer for an animated ASCII `"spider"`,
  `"ghost"`, `"pumpkin"` or `"bat"`, or your own SVG URL or markup.
- Mark children with `data-ascii` to tune how they take part:
  `html.Div(..., **{"data-ascii": "surface"})` for cards, `"fade"` for buttons
  and chips, `"media"` to draw any element as a glyph texture, `"skip"` to leave
  a subtree alone. Keep `"surface"` for cards that hold still: on a card whose
  own content reloads, ascii-reveal 0.3.0 draws the loading shimmer once for the
  card and again for each thing inside it, one on top of the other. Leave such a
  card unmarked and the shimmer runs only where its text and images were.
- Colors and font are CSS custom properties on the wrapper, set through `style`:
  `--ascii-accent`, `--ascii-glyph`, `--ascii-flash`, `--ascii-mascot`,
  `--ascii-skeleton`, `--ascii-font`.
- `Skeleton(lines=3)` draws a paragraph; `Skeleton(rows=4, width=64, height=64,
  circle=True)` a block for an image or avatar. `variant` is `"dither"`,
  `"scan"`, `"braille"` or `"terminal"`. Inside a `Reveal` a skeleton is left
  alone while loading, and whatever replaces it decodes in.

`origin` (`"center"`, `"top-left"`, `"pointer"` or `{"x": ..., "y": ...}`) is
where the wave starts, `selector` limits the effect to matching content,
`shimmer=False` leaves the wait empty, and `lazy` and `reveal_on_mount` shape
the first reveal. With `prefers-reduced-motion` nothing is drawn: stale content
is hidden while loading and the new fades in. On a device that cannot keep up
(eight frames over 45 ms) the effect finishes at once and fades for the next four
seconds; `fallback=False` opts out.

`Reveal` takes `rate` (upstream's `speed`) but no `size`, `color` or `playing`:
it has no geometry or ink of its own, and it runs once per load rather than
looping. That is why `dlc.ascii_reveal` is not in `dlc.list_libraries()`, which
lists the spinner families. Custom preset objects, mascot draw functions and the
`onRevealComplete` callback are not wrapped.

## Relative tempo

`rate` is a rate, not a duration. `1.0` reproduces the tempo the upstream
component runs at on its own, and the value is translated per family in the
wrappers: a duration in milliseconds for loading-dev, epic and premium,
seconds per loop for ldrs, a multiplier for react-spinners, m3, flicker and
loadersz, a percentage for spinners-react, an offset for
react-loading-indicators, and seconds per cycle (inverted) for gridora.

That baseline is per spinner, not per family. `loading_dev.Compass` is normally
500ms and `loading_dev.Slide` is 2400ms, so `rate=1.0` gives each of them its
own tempo and `rate=2.0` halves both. `react-loader-spinner` has no tempo prop,
so `rate` does nothing there.

## Compared with dash-loading-spinners

[dash-loading-spinners](https://github.com/sidneykung/dash-loading-spinners) is
a focused package built largely around react-spinners-era indicators. `dlc` is
not a rename or a silent re-export of it. The goals differ:

- A multi-upstream umbrella with stable namespaces, `dlc.<family>.<Component>`
- An explicit React 19 / Dash ≥4.5 floor, driven by loading-dev
- A license inventory and NOTICE covering every wrapped family
- Room to add families without flattening name collisions

Where the APIs overlap, credit upstream; this is honest coexistence, not a
drop-in replacement.

## Contributing

Pull requests only, against `main`. Family wrappers land as focused follow-up
PRs, one family or a small batch per PR. This repo squash-merges, so **the PR
title becomes the commit subject on `main`**. Releases are cut by
[release-please](https://github.com/googleapis/release-please) from that
subject, so the PR title must carry a
[Conventional Commits](https://www.conventionalcommits.org/) type (`feat:`,
`fix:`, etc.). See [CONTRIBUTING.md](CONTRIBUTING.md) for the full rules.

Local setup:

```bash
pixi install           # Python, Node, Dash, the gallery's deps, test tooling
npm install
pixi run build         # JS bundle + generated Python wrappers
pixi run python usage.py   # minimal demo app
pixi run gallery       # the full gallery, http://127.0.0.1:8050/
pixi run test
```

The deployed gallery runs under gunicorn (`gallery:server`); `pixi run serve`
does the same locally.

`pixi run build-js` alone is enough when you have only changed React or CSS
under `src/`.

## License

MIT, Copyright (c) 2026 Phyla Technologies. See [LICENSE](LICENSE). Wrapped
third-party libraries remain under their own licenses, listed in the inventory.
