import React from 'react';
import PropTypes from 'prop-types';
import {Benday} from './vendor/benday';
import {wrapperClass} from '../../contract';

/**
 * BendayLogo -- Dash wrapper for benday: any image halftoned into dots and
 * animated as a thinking indicator, on a 2D canvas.
 *
 * `rate` maps to upstream `speed` (speed = rate) and `playing` to
 * `paused = !playing`. benday takes `currentColor` natively, so an unset
 * `color` follows the page text color. Images from another origin need CORS
 * to be rasterized; a same-origin URL or a data URI always works.
 */
const BendayLogo = (props) => {
    const {
        id, className, style,
        src, dot_map, bake, preset, state, size, fit, color, dot_scale, shape,
        glow, padding, weight, reduced_motion, aria_label,
        speed, rate, paused, playing,
    } = props;

    const resolvedSpeed = speed !== undefined && speed !== null ? speed : rate;
    const resolvedPaused = paused !== undefined && paused !== null ? paused
        : (playing !== undefined && playing !== null ? !playing : undefined);

    const upstream = {
        src,
        dotMap: dot_map || undefined,
        bake,
        preset,
        state,
        size: size > 0 ? size : undefined,
        fit,
        color: color || undefined,
        dotScale: dot_scale,
        shape,
        glow,
        padding,
        weight,
        reducedMotion: reduced_motion,
        speed: resolvedSpeed,
        paused: resolvedPaused,
        'aria-label': aria_label || undefined,
    };
    Object.keys(upstream).forEach((key) => (upstream[key] === undefined || upstream[key] === null) && delete upstream[key]);

    return (
        <div
            id={id}
            className={wrapperClass(className, playing)}
            style={{width: 'fit-content', ...style}}
        >
            <Benday {...upstream} />
        </div>
    );
};

BendayLogo.defaultProps = {};

BendayLogo.propTypes = {
    /** The ID used to identify this component in Dash callbacks. */
    id: PropTypes.string,
    /** CSS class applied to the outer wrapper. */
    className: PropTypes.string,
    /** Inline styles applied to the outer wrapper. */
    style: PropTypes.object,

    /**
     * The image to halftone into dots: a URL or a data URI. It is rasterized
     * once in the browser, so a URL on another origin needs CORS headers.
     * Ignored when `dot_map` is given.
     */
    src: PropTypes.string,
    /**
     * A pre-baked dot map (the JSON benday's bake produces), drawn instead of
     * `src`. Skips the in-browser rasterizing.
     */
    dot_map: PropTypes.object,
    /**
     * Options for the in-browser bake of `src`: grid (dots across the longest
     * side, default 24), threshold, gamma, maskMode ("auto", "alpha" or
     * "luma"), invert, dilate, trim and workingSize. Ignored with `dot_map`.
     */
    bake: PropTypes.object,
    /**
     * The motion preset: "contour", "shimmer", "ripple", "breathe", "scan",
     * "cascade", "weave", "rain", "swirl", "orbit", "comet", "radar",
     * "pinwheel", "beacon", "flicker", "wave", "equalizer", "resolve",
     * "scatter", "magnetic" or "glitch". Defaults to "contour".
     */
    preset: PropTypes.oneOf([
        'contour', 'shimmer', 'ripple', 'breathe', 'scan', 'cascade', 'weave',
        'rain', 'swirl', 'orbit', 'comet', 'radar', 'pinwheel', 'beacon',
        'flicker', 'wave', 'equalizer', 'resolve', 'scatter', 'magnetic', 'glitch',
    ]),
    /**
     * "thinking" runs the preset; "idle" and "done" settle the dots back
     * into the crisp mark. Defaults to "thinking".
     */
    state: PropTypes.oneOf(['thinking', 'idle', 'done']),
    /**
     * Rendered size in CSS pixels: the square's side, or the width when `fit`
     * is "natural". Default 64.
     */
    size: PropTypes.number,
    /**
     * "square" draws in a size by size box; "natural" follows the image's
     * aspect ratio, which wordmarks need. Default "square".
     */
    fit: PropTypes.oneOf(['square', 'natural']),
    /**
     * Dot color as any CSS color. Leave unset for "currentColor", the text
     * color of the page where the loader sits.
     */
    color: PropTypes.string,
    /**
     * Dot size against a full-coverage halftone dot; 1 lets solid ink paint
     * solid. Default 0.62.
     */
    dot_scale: PropTypes.number,
    /** Dot shape: "circle", "square" or "diamond". Default "circle". */
    shape: PropTypes.oneOf(['circle', 'square', 'diamond']),
    /** Glow radius as a fraction of the dot size; 0 (default) disables it. */
    glow: PropTypes.number,
    /** Inset around the mark as a fraction of the box. Default 0.06. */
    padding: PropTypes.number,
    /**
     * How strongly ink coverage drives each dot's painted area, 0 to 1.
     * Default 0.5.
     */
    weight: PropTypes.number,
    /**
     * "auto" (default) follows the visitor's prefers-reduced-motion setting
     * live; true or false pins it. Reduced motion shows the still mark.
     */
    reduced_motion: PropTypes.oneOfType([PropTypes.bool, PropTypes.oneOf(['auto'])]),
    /** Accessible label on the canvas. Defaults to "Thinking...", "Idle" or "Done" by state. */
    aria_label: PropTypes.string,

    /**
     * Upstream tempo multiplier. Prefer `rate` for the common contract; an
     * explicit `speed` wins over `rate`.
     */
    speed: PropTypes.number,
    /**
     * Upstream pause flag. When `playing` is set and `paused` is not,
     * paused = !playing. An explicit `paused` wins.
     */
    paused: PropTypes.bool,
    /**
     * Relative tempo: 1.0 is normal, 2.0 twice as fast. Mapped to upstream
     * speed = rate. Leave unset to keep the default.
     */
    rate: PropTypes.number,
    /** Set to False to freeze the animation on its current frame. */
    playing: PropTypes.bool,
};

export default BendayLogo;
