import React, {useEffect, useState} from 'react';
import PropTypes from 'prop-types';
import {AsciiReveal} from 'ascii-reveal';

const isSet = (value) => value !== undefined && value !== null;

/**
 * AsciiRevealReveal -- Dash wrapper for ascii-reveal's `AsciiReveal`: wrap any
 * layout, and while it loads the text, images, canvases and videos inside
 * scramble into ASCII glyphs, then decode back into place. The effect is one
 * canvas drawn above the real content, so nothing shifts and screen readers
 * keep reading the real text.
 *
 * Left unset, `loading` follows Dash: it is true while a callback is updating
 * a component inside this one (or this one's own `children`), the way
 * dcc.Loading decides. Set `loading` to drive it yourself.
 *
 * Mark children with `data-ascii`: "surface" for cards and panels, "fade" for
 * buttons and chips, "media" to draw any element as a glyph texture, "skip"
 * to leave a subtree alone. Colors and font are CSS custom properties read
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
        loading, delay_show, preset, duration, speed, origin, selector,
        reveal_on_mount, shimmer, mascot, lazy, fallback,
        rate,
    } = props;

    // The renderer keys its loading map by JSON-encoded component path. A
    // descendant's key extends this component's own, as in dcc.Loading.
    const ctx = window.dash_component_api.useDashContext();
    const own = JSON.stringify(ctx.componentPath);
    const inside = own.slice(0, -1) + ',';
    const busy = ctx.useSelector((state) => Object.keys(state.loading).some((key) => {
        const pending = state.loading[key];
        return key === own
            ? pending.some((entry) => entry.property === 'children')
            : key.startsWith(inside) && pending.length > 0;
    }));
    const wanted = isSet(loading) ? loading : busy;

    // `active` trails `wanted` by a timer, for two reasons. Rising, it waits
    // delay_show ms, so a callback that answers sooner never scrambles the
    // content. Falling, it waits one task: the renderer clears its loading
    // state before it applies the callback's result (later in the same
    // task), and upstream decodes whatever is in the DOM when loading turns
    // false. Told at once, it would decode the old content and the new
    // would pop in undecoded.
    const [active, setActive] = useState(wanted);
    useEffect(() => {
        const timer = setTimeout(() => setActive(wanted), (wanted && delay_show) || 0);
        return () => clearTimeout(timer);
    }, [wanted, delay_show]);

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
        <AsciiReveal id={id} className={className} style={style} loading={active} {...reveal}>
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
     * or its own `children`.
     */
    loading: PropTypes.bool,
    /**
     * Milliseconds loading must last before the content scrambles out, so a
     * fast callback leaves it alone. Default 0.
     */
    delay_show: PropTypes.number,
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
    /** Decode the content once when the component mounts. Default True. */
    reveal_on_mount: PropTypes.bool,
    /** Show the glyph shimmer while loading. Default True. */
    shimmer: PropTypes.bool,
    /**
     * An animated ASCII mascot instead of the shimmer while loading:
     * "spider", "ghost", "pumpkin", "bat", an SVG URL, or SVG markup.
     */
    mascot: PropTypes.string,
    /**
     * Decode sections below the fold as they scroll into view rather than
     * all at once. Default True.
     */
    lazy: PropTypes.bool,
    /**
     * When frames run long, finish at once and fade for the next 10 s
     * instead of stuttering. Default True.
     */
    fallback: PropTypes.bool,

    /**
     * Relative tempo: 1.0 is the effect's own tempo, 2.0 twice as fast.
     * Mapped to upstream speed = rate. Leave unset to keep the default.
     */
    rate: PropTypes.number,
};

export default AsciiRevealReveal;
