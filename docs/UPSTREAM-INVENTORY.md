# Upstream inventory: dash-loading-components (`dlc`)

**Package license:** MIT (this repo). Upstream licenses in the SPDX column.  
**Baseline:** React ≥19 / Dash ≥4.5 (hard requirement for shipping `loading_dev`).

Update this table when a family is added, version-pinned, or wrap status changes. See also root `NOTICE`.

## Wrapped families

| dlc namespace | Upstream npm + version | SPDX | Homepage / repo | React peers | Wrap status | Notes |
|--------------|------------------------|------|-----------------|-------------|-------------|-------|
| `loading_dev` | [loading-dev](https://www.npmjs.com/package/loading-dev) **0.3.4** | MIT | [loading.dev](https://loading.dev/) · [jakubkrehel/loading](https://github.com/jakubkrehel/loading) | ≥19 | `wrapped` | Product tent-pole; drives React 19 / Dash ≥4.5 floor |
| `ldrs` | [ldrs](https://www.npmjs.com/package/ldrs) **1.1.9** | MIT | [uiball.com/ldrs](https://uiball.com/ldrs/) · [GriffinJohnston/ldrs](https://github.com/GriffinJohnston/ldrs) | none declared | `wrapped` | Per-component CSS imports |
| `spinners` | [react-spinners](https://www.npmjs.com/package/react-spinners) **0.17.1** | MIT | [npm](https://www.npmjs.com/package/react-spinners) · [davidhu2000/react-spinners](https://github.com/davidhu2000/react-spinners) | ^16–^19 | `wrapped` | Classic zoo; also used by dash-loading-spinners |
| `spinners_react` | [spinners-react](https://www.npmjs.com/package/spinners-react) **1.0.11** | MIT | [npm](https://www.npmjs.com/package/spinners-react) · [adexin/spinners-react](https://github.com/adexin/spinners-react) | ^16–^19 | `wrapped` | Not in dash-loading-spinners |
| `loader_spinner` | [react-loader-spinner](https://www.npmjs.com/package/react-loader-spinner) **8.0.2** | MIT | [npm](https://www.npmjs.com/package/react-loader-spinner) · [mhnpd/react-loader-spinner](https://github.com/mhnpd/react-loader-spinner) | ≥17 `<20` | `wrapped` | High wrap friction (styled-components); own PR after core |
| `premium` | [premium-react-loaders](https://www.npmjs.com/package/premium-react-loaders) **4.2.0** | MIT | [npm](https://www.npmjs.com/package/premium-react-loaders) | ^18 \|\| ^19 | `wrapped` | One CSS import |
| `indicators` | [react-loading-indicators](https://www.npmjs.com/package/react-loading-indicators) **1.0.1** | MIT | [npm](https://www.npmjs.com/package/react-loading-indicators) | ≥16.8 | `wrapped` | Low friction |
| `svg_spinners` | [react-svg-spinners](https://www.npmjs.com/package/react-svg-spinners) **0.3.1** | MIT | [npm](https://www.npmjs.com/package/react-svg-spinners) · [theme-park/react-svg-spinners](https://github.com/theme-park/react-svg-spinners) | **^18.2 only** | `gated` | Do not merge until React 19 peer resolved (override/fork) or deferred |
| `m3` | [@alerix/m3-loading-indicator](https://www.npmjs.com/package/@alerix/m3-loading-indicator) **1.0.5** | Apache-2.0 | [npm](https://www.npmjs.com/package/@alerix/m3-loading-indicator) | ≥18 | `wrapped` | Day-one (LARGER): include with `epic`; Apache-2.0 OK with MIT wrapper + NOTICE |
| `epic` | [react-epic-spinners](https://www.npmjs.com/package/react-epic-spinners) **0.6.0** | MIT | [npm](https://www.npmjs.com/package/react-epic-spinners) · [bondz/react-epic-spinners](https://github.com/bondz/react-epic-spinners) | ≥16.8 | `wrapped` | Day-one (LARGER): include with `m3`; styled-components friction |
| `flicker` | [flicker-dot](https://www.npmjs.com/package/flicker-dot) **0.1.4** | MIT | [flicker.laurie.fyi](https://flicker.laurie.fyi) · [laurieesc/flicker-dot](https://github.com/laurieesc/flicker-dot) | ≥18 | `wrapped` | Player only; the 63 presets are PhylaTech originals (MIT, this repo). The flicker.laurie.fyi gallery patterns are not open source and are not redistributed |
| `gridora` | [gridora](https://www.npmjs.com/package/gridora) **0.3.0** | MIT | [gridora.gabrielayer.com](https://gridora.gabrielayer.com) · [0x65dgerunner/gridora](https://github.com/0x65dgerunner/gridora) | ≥18 | `wrapped` | 133 motion variants + bitmap-font text. The studio site patterns are not redistributed; user-pasted `sequence=` inputs are their own |
| `loadersz` | [loadersz](https://www.npmjs.com/package/loadersz) **0.9.0** | MIT | [loadersz.vercel.app](https://loadersz.vercel.app) · [lumberjacque/loadersz-core](https://github.com/lumberjacque/loadersz-core) | ≥18 | `wrapped` | 160 canvas-based loaders via a native Web Component. Includes a chart-shaped group (heatmap, sankey, treemap, candlestick, bar chart). The first nine state names overlap with thinking-orbs (independently implemented; see NOTICE) |
| `thinking_orbs` | [thinking-orbs](https://www.npmjs.com/package/thinking-orbs) **0.3.2** | MIT | [libraries.dev/orbs](https://libraries.dev/orbs) · [Jakubantalik/Libraries.dev](https://github.com/Jakubantalik/Libraries.dev/tree/main/packages/thinking-orbs) | ≥18 | `wrapped` | One `Orb` component, nine states, plain 2D canvas, monochrome until `color` tints it. Upstream draws at 64, 32 and 20 only; `dlc` snaps any `size` to the nearest and CSS-scales. Not the newer, unrelated `@yogesharc/thinking-orbs` |
| `ai_spinner` | [@x-mesh/ai-spinner](https://www.npmjs.com/package/@x-mesh/ai-spinner) **0.3.0** | MIT | [x-mesh.github.io/ai-spinner](https://x-mesh.github.io/ai-spinner/) · [x-mesh/ai-spinner](https://github.com/x-mesh/ai-spinner) | ≥18 | `wrapped` | One `Spinner` component: 72 canvas style sets (`set`) x nine states (`state`), any CSS `color`, any `size`. All sets are bundled (about +173 kB min, +57 kB gzip). A third AI-status family: same state names as thinking-orbs and loadersz, independently implemented |
| `robot_heads` | [robot-heads](https://www.npmjs.com/package/robot-heads) **0.3.0** | MIT | [robot-heads.fayaz.workers.dev](https://robot-heads.fayaz.workers.dev) · [fayazara/robot-heads](https://github.com/fayazara/robot-heads) | ≥18 | `wrapped` | One `RobotHead` component, four shapes, nine states, plain 2D canvas. Very new, single maintainer (last push 2026-10-10): pinned exactly, re-check maintenance on each bump. The head draws past its `size` box, so leave headroom. State names overlap `thinking_orbs` and `loadersz` in wording only |
| `withicons` | [@withicons/loaders](https://www.npmjs.com/package/@withicons/loaders) **0.6.0** | MIT | [withicons.com/loaders.html](https://withicons.com/loaders.html) · [withevergrow/withicons](https://github.com/withevergrow/withicons) | ≥17 | `wrapped` | 50 illustrated inline-SVG loaders (CSS animation) plus `Morph`. Upstream has 34 art styles at ~0.8 MB each; only `line`, `duo`, `sketch` and `pixel` are bundled (webpack limits upstream's dynamic style import to `line`). `Morph` fetches plain icon names from jsdelivr at runtime; `loader:<name>` items are offline. The `done()` completion call is not wrapped. Brand new (first publish 2026-10-19), pinned exact |
| `agent_orbs` | [@yogesharc/thinking-orbs](https://www.npmjs.com/package/@yogesharc/thinking-orbs) **0.1.2** | MIT | [thinkingorbs.com](https://thinkingorbs.com) · [yogesharc/thinking-orbs](https://github.com/yogesharc/thinking-orbs) | ≥18 (optional) | `wrapped` | One `Orb` component, SVG, draws in `currentColor` at any size. Nine states, 23 variants. `shape` (4 opt-in shapes) and `render` (7 opt-in styles) are string enums mapped to upstream's objects in the React layer; custom shapes and renders are not exposed. Pre-1.0, pinned exactly. Unrelated to `thinking_orbs` (see NOTICE) |
| `ascii_reveal` | [ascii-reveal](https://www.npmjs.com/package/ascii-reveal) **0.3.0** | MIT | [quanhoangindex.github.io/ascii-reveal](https://quanhoangindex.github.io/ascii-reveal/) · [quanhoangindex/ascii-reveal](https://github.com/quanhoangindex/ascii-reveal) | ≥17 (optional) | `wrapped` | A loading wrapper, not a spinner: `Reveal` scrambles its children into ASCII glyphs while a Dash callback updates anything inside it and decodes the result; `Skeleton` is a glyph placeholder. Not in the spinner registry (no `size`, `color` or `playing`). `Reveal` reads loading from the renderer's callback pipeline (asked for until applied) rather than the loading map `dcc.Loading` reads, which clears before a result is applied and between the callbacks of a chain; it also hides content that lands mid-load. Custom preset objects, mascot draw functions and `onRevealComplete` are not wrapped. Known upstream issue in 0.3.0: the loading shimmer overlaps itself inside a `data-ascii="surface"` element whose content reloads. No runtime dependencies; adds about 48 kB minified, 17.5 kB gzip to the bundle (measured against the 0.1.5 build) (upstream claims about 15 kB gzip for itself). Pre-1.0 (first publish 2026-10-25), pinned exactly |
| `lab` | none (PhylaTech originals) | MIT | [this repo](https://github.com/PhylaTech/dash-loading-components) | ≥18 | `original` | Two SVG spinners drawn here, animated with CSS: `HplcTrace` and `WellPlate`. No upstream package; MIT with this repo |

## Hard skips (license: do not wrap)

| Upstream | SPDX | Reason |
|----------|------|--------|
| [css-spinners](https://www.npmjs.com/package/css-spinners) | GPL-3.0 | Incompatible with MIT product distribution without Legal exception |
| [react18-loaders](https://www.npmjs.com/package/react18-loaders) | MPL-2.0 | Avoid unless Legal OK |

## Layout

Wrappers live under `src/lib/components/<family>/` with prefixed React names. The Python namespaces `dlc.<family>.*` re-export them under short names.

## Column legend

| Column | Meaning |
|--------|---------|
| Wrap status | `wrapped` = shipped in the package; `gated` = blocked on an upstream peer or a licensing decision |
| React peers | Declared upstream peerDependency range (npm), not our package floor |
