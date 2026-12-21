import React, {useEffect, useRef, useState} from 'react';
import PropTypes from 'prop-types';
import {AsciiReveal} from 'ascii-reveal';

const isSet = (value) => value !== undefined && value !== null;

// The stages a callback passes through in the renderer's store, from asked
// for to result applied.
const PIPELINE = ['requested', 'prioritized', 'blocked', 'executing', 'watched', 'executed'];

/**
 * AsciiRevealReveal -- Dash wrapper for ascii-reveal's `AsciiReveal`: wrap any
 * layout, and while it loads the text, images, canvases and videos inside
 * scramble into ASCII glyphs, then decode back into place. The effect is one
 * canvas drawn above the real content, so nothing shifts and screen readers
 * keep reading the real text.
 *
 * Left unset, `loading` follows Dash: it is true while a callback is updating
 * a component inside this one (or this one's own `children`), as dcc.Loading
 * decides, and it holds across a chain of callbacks and through a background
 * callback's polling, so one load is one scramble and one decode. Clientside
 * callbacks do not count. Set `loading` to drive it yourself.
 *
 * Mark children with `data-ascii`: "surface" for cards and panels, "fade" for
 * buttons and chips, "media" to draw any element as a glyph texture, "skip"
 * to leave a subtree alone. Keep "surface" for cards that hold still: on a
 * card whose own content reloads, the loading shimmer is drawn once for the
 * card and again for each thing in it, one on top of the other. Colors and font are CSS custom properties read
 * from this wrapper, so set them in `style`: `--ascii-accent`,
 * `--ascii-glyph`, `--ascii-flash`, `--ascii-mascot`, `--ascii-font`,
 * `--ascii-surface`.
 *
 * `rate` maps to upstream `speed` (both multiply the tempo). There is no
 * `size`, `color` or `playing`: the effect takes its geometry and ink from
 * the content it covers, and it runs once per load rather than looping.
 */
const AsciiRevealReveal = (props) => {
    const {
        id, className, style, children,
        loading, delay_show, target_components, preset, duration, speed, origin, selector,
        reveal_on_mount, shimmer, mascot, lazy, fallback,
        rate,
    } = props;

    // What Dash is still working on: the outputs of every callback in the
    // renderer's pipeline, from asked for to result applied. That is wider
    // than the loading map dcc.Loading reads, which is set only while the
    // request is in flight: it clears before the result reaches the layout
    // (decoding then would decode the old content and let the new pop in)
    // and stays clear while the next callback of a chain queues up. The map
    // is only the floor, should a renderer ever come without the pipeline.
    const ctx = window.dash_component_api.useDashContext();
    const own = JSON.stringify(ctx.componentPath);
    const inside = own.slice(0, -1) + ',';
    // target_components narrows it the way dcc.Loading's does: only these
    // ids, and for each either any property ("*") or the ones named.
    const targeted = ({id, property}) => {
        if (!target_components) {
            return true;
        }
        const wanted = target_components[typeof id === 'string' ? id : JSON.stringify(id, Object.keys(id).sort())];
        return wanted === '*' || (Array.isArray(wanted) ? wanted.includes(property) : wanted === property);
    };
    const busy = ctx.useSelector((state) => {
        const outputs = state.callbacks
            ? PIPELINE
                .flatMap((stage) => state.callbacks[stage] || [])
                // Clientside callbacks answer within the frame: nothing to wait for.
                .filter((cb) => cb.getOutputs && !(cb.callback && cb.callback.clientside_function))
                .flatMap((cb) => cb.getOutputs(state.paths).flat())
                .filter((output) => output && output.path)
                .map((output) => ({...output, key: JSON.stringify(output.path)}))
            : Object.keys(state.loading).flatMap(
                (key) => state.loading[key].map((entry) => ({...entry, key}))
            );
        // A descendant's key extends this component's own.
        return outputs.some((output) => targeted(output) && (
            output.key === own ? output.property === 'children' : output.key.startsWith(inside)
        ));
    });
    const wanted = isSet(loading) ? loading : busy;

    // Loading only counts once it has outlasted delay_show, so a callback
    // that answers sooner never scrambles the content.
    const [outlasted, setOutlasted] = useState(false);
    useEffect(() => {
        if (!wanted || !delay_show) {
            return undefined;
        }
        const timer = setTimeout(() => setOutlasted(true), delay_show);
        return () => {
            clearTimeout(timer);
            setOutlasted(false);
        };
    }, [wanted, delay_show]);
    const active = wanted && (!delay_show || outlasted);

    // Upstream hides what is there when loading starts. Content that lands
    // while it is still loading (the first result of a chain of callbacks)
    // would sit readable under the shimmer, so hide it as it arrives; the
    // decode then finds it hidden like the rest.
    const handle = useRef(null);
    useEffect(() => {
        const root = handle.current && handle.current.element;
        if (!active || !root) {
            return undefined;
        }
        const ours = (node) => (node.nodeType === Node.ELEMENT_NODE ? node : node.parentElement);
        const observer = new MutationObserver((records) => {
            // Upstream's own canvases come and go in its overlay.
            if (records.some((record) => !ours(record.target).closest('.ar-overlay'))) {
                handle.current.hide({instant: true});
            }
        });
        observer.observe(root, {childList: true, characterData: true, subtree: true});
        return () => observer.disconnect();
    }, [active]);

    const reveal = {
        preset,
        duration,
        speed: isSet(speed) ? speed : rate,
        origin,
        selector,
        revealOnMount: reveal_on_mount,
        shimmer,
        mascot,
        lazy,
        fallback,
    };
    // Upstream fills its defaults by destructuring, which null defeats.
    Object.keys(reveal).forEach((key) => isSet(reveal[key]) || delete reveal[key]);

    return (
        <AsciiReveal ref={handle} id={id} className={className} style={style} loading={active} {...reveal}>
            {children}
        </AsciiReveal>
    );
};

AsciiRevealReveal.defaultProps = {};

AsciiRevealReveal.propTypes = {
    /** The ID used to identify this component in Dash callbacks. */
    id: PropTypes.string,
    /** CSS class applied to the wrapper. */
    className: PropTypes.string,
    /**
     * Inline styles applied to the wrapper (it is always position: relative).
     * The effect's colors and font are CSS custom properties set here, e.g.
     * {"--ascii-accent": "#f97316"}.
     */
    style: PropTypes.object,
    /** The content that scrambles and decodes. */
    children: PropTypes.node,

    /**
     * True scrambles the content out and shows a glyph shimmer; back to False
     * decodes the new content into place. Unset (the default) follows Dash:
     * loading while a callback is updating anything inside this component,
     * or its own `children`, from the moment it is asked for until its
     * result is on the page.
     */
    loading: PropTypes.bool,
    /**
     * Milliseconds loading must last before the content scrambles out, so a
     * fast callback leaves it alone. Default 0.
     */
    delay_show: PropTypes.number,
    /**
     * Follow only these components, as dcc.Loading does: a dict of component
     * id to the property that counts, a list of properties, or "*" for any,
     * e.g. {"report": "children", "chart": "*"}. A pattern-matching id is
     * named as Dash writes it, keys sorted and no spaces:
     * '{"index":1,"type":"cell"}'. Unset, every component inside this one
     * counts. Ignored while `loading` is set.
     */
    target_components: PropTypes.objectOf(
        PropTypes.oneOfType([PropTypes.string, PropTypes.arrayOf(PropTypes.string)])
    ),
    /**
     * Glyph set, timing and image style: "decode" (the default, light glyphs
     * condensing to dense ones), "dither" (block shading, images in their own
     * colors), "terminal" (a cursor leads each character) or "blueprint"
     * (line glyphs in the accent color).
     */
    preset: PropTypes.oneOf(['decode', 'dither', 'terminal', 'blueprint']),
    /**
     * "fast" (the default) makes data readable about 400 ms after it lands;
     * "cinematic" is the slower, showier wave.
     */
    duration: PropTypes.oneOf(['fast', 'cinematic']),
    /**
     * Upstream playback multiplier on top of `duration`: 2 is twice as fast.
     * Prefer `rate` for the common contract; an explicit `speed` wins.
     */
    speed: PropTypes.number,
    /**
     * Where the wave starts: "center" (the default), "top-left", "pointer"
     * (the last pointer position) or {"x": ..., "y": ...} in viewport pixels.
     */
    origin: PropTypes.oneOfType([
        PropTypes.oneOf(['center', 'top-left', 'pointer']),
        PropTypes.exact({x: PropTypes.number.isRequired, y: PropTypes.number.isRequired}),
    ]),
    /** Only animate content inside elements matching this CSS selector. */
    selector: PropTypes.string,
    /**
     * Decode the content once when the component mounts. Default True. A
     * wrapper that mounts already loading starts scrambled either way.
     */
    reveal_on_mount: PropTypes.bool,
    /** Show the glyph shimmer while loading. Default True. */
    shimmer: PropTypes.bool,
    /**
     * An animated ASCII mascot instead of the shimmer while loading:
     * "spider", "ghost", "pumpkin", "bat", an SVG URL, or SVG markup.
     */
    mascot: PropTypes.string,
    /**
     * On the mount reveal, hold sections below the fold back and decode
     * each as it scrolls into view, rather than all at once. Default True.
     */
    lazy: PropTypes.bool,
    /**
     * When the device cannot keep up (eight frames over 45 ms), finish at
     * once and fade instead of decoding for the next four seconds.
     * Default True.
     */
    fallback: PropTypes.bool,

    /**
     * Relative tempo: 1.0 is the effect's own tempo, 2.0 twice as fast.
     * Mapped to upstream speed = rate. Leave unset to keep the default.
     */
    rate: PropTypes.number,
};

export default AsciiRevealReveal;
