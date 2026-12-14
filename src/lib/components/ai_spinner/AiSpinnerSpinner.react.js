import React from 'react';
import PropTypes from 'prop-types';
import {Spinner} from '@x-mesh/ai-spinner';
import {SPINNER_SETS} from '@x-mesh/ai-spinner/sets';
import {wrapperClass} from '../../contract';

/**
 * AiSpinnerSpinner -- Dash wrapper for @x-mesh/ai-spinner.
 *
 * Upstream's `set` is a style object; Dash passes the set id as a string and
 * this wrapper looks it up in SPINNER_SETS. Both Spinner and SPINNER_SETS are
 * imported by name so webpack cannot tree-shake them (the package declares
 * sideEffects: false).
 *
 * `rate` maps to upstream `speed` as: speed = rate (both are multipliers).
 * `playing` maps to `paused = !playing`. An explicit native prop wins.
 * `color` is forwarded only when set, so the gallery accent cannot override
 * the library's own ink unless the caller asks for a colour.
 */
const SETS_BY_ID = Object.fromEntries(SPINNER_SETS.map((entry) => [entry.id, entry]));

const resolveSet = (value) => {
    if (value === undefined || value === null || value === '') {
        return undefined;
    }
    if (typeof value === 'string') {
        return SETS_BY_ID[value] || SETS_BY_ID.matrix;
    }
    return value;
};

const AiSpinnerSpinner = (props) => {
    const {
        id, className, style, children,
        set, state, size, theme, color, speed, paused, start_at,
        aria_label, decorative,
        rate, playing,
    } = props;

    const resolvedSpeed = speed !== undefined && speed !== null ? speed
        : (rate !== undefined && rate !== null ? rate : undefined);
    const resolvedPaused = paused !== undefined && paused !== null ? paused
        : (playing !== undefined && playing !== null ? !playing : undefined);
    const resolvedSet = resolveSet(set);

    const spinner = {
        set: resolvedSet,
        state: state || 'working',
        size,
        theme,
        color: color || undefined,
        speed: resolvedSpeed,
        paused: resolvedPaused,
        startAt: start_at,
        'aria-label': aria_label,
        decorative,
    };
    Object.keys(spinner).forEach((key) => spinner[key] === undefined && delete spinner[key]);

    return (
        <div id={id} className={wrapperClass(className, playing)} style={style}>
            <Spinner {...spinner} />
            {children}
        </div>
    );
};

AiSpinnerSpinner.defaultProps = {};

AiSpinnerSpinner.propTypes = {
    /** The ID used to identify this component in Dash callbacks. */
    id: PropTypes.string,
    /** CSS class applied to the outer wrapper. */
    className: PropTypes.string,
    /** Inline styles applied to the outer wrapper. */
    style: PropTypes.object,
    /**
     * Nested content. Dash Loading uses this when the spinner wraps children;
     * it is rendered after the canvas.
     */
    children: PropTypes.node,
    /**
     * Dash loading state, so this component can be used with dcc.Loading.
     */
    loading_state: PropTypes.shape({
        is_loading: PropTypes.bool,
        prop_name: PropTypes.string,
        component_name: PropTypes.string,
    }),

    /**
     * Style set id. One of the 72 canvas styles (e.g. "galaxy", "matrix",
     * "knot"). Defaults to "matrix". Callbacks can drive this live.
     */
    set: PropTypes.oneOf([
        'matrix', 'bars', 'dial', 'strokes', 'blob', 'quad', 'glyph', 'hive',
        'halo', 'bounce', 'facet', 'eyes', 'sprout', 'tide', 'goo', 'pond',
        'cards', 'mochi', 'ribbon', 'bloom', 'dust', 'flock', 'moire', 'tunnel',
        'pendulum', 'spiro', 'worm', 'glitch', 'domino', 'ridge', 'halftone',
        'coil', 'kaleido', 'wire', 'ferro', 'harp', 'comet', 'galaxy', 'knot',
        'swirl', 'cells', 'drip', 'burst', 'truchet', 'iso', 'gyro', 'spark',
        'jelly', 'fizz', 'cloth', 'globe', 'fold', 'sand', 'bokeh', 'smoke',
        'field', 'chain', 'flame', 'aurora', 'twister', 'radar', 'pulse',
        'plexus', 'marble', 'helix', 'aura', 'shatter', 'confetti', 'dash',
        'ricochet', 'stamp', 'rev',
    ]),
    /**
     * Which AI-activity animation to show: "working", "searching", "solving",
     * "listening", "connecting", "weaving", "composing", "breathing" or
     * "shaping". Defaults to "working". Callbacks can drive this live.
     */
    state: PropTypes.oneOf([
        'working', 'searching', 'solving', 'listening', 'connecting',
        'weaving', 'composing', 'breathing', 'shaping',
    ]),
    /**
     * Square canvas side in CSS pixels. Any size is valid; below 32 each
     * set switches to its coarser compact design. Default 64.
     */
    size: PropTypes.number,
    /**
     * Ink source: "auto" uses the canvas CSS color (follows the page),
     * "light" and "dark" use a fixed ink. `color` overrides this when set.
     * Default "auto".
     */
    theme: PropTypes.oneOf(['auto', 'light', 'dark']),
    /**
     * CSS colour used as ink in any theme. Leave unset for the library's
     * own palette (theme-based ink). Empty string is treated as unset.
     */
    color: PropTypes.string,
    /**
     * Upstream tempo multiplier. 1 = normal speed. Prefer `rate` for the
     * common contract; an explicit `speed` wins over `rate`.
     */
    speed: PropTypes.number,
    /**
     * Upstream pause flag. When `playing` is set and `paused` is not,
     * paused = !playing. An explicit `paused` wins.
     */
    paused: PropTypes.bool,
    /**
     * Animation time in seconds. When paused, the spinner shows this frame.
     * Unset follows the shared clock.
     */
    start_at: PropTypes.number,
    /**
     * Accessible name on the canvas. Defaults to "Assistant is " plus the state.
     */
    aria_label: PropTypes.string,
    /**
     * Hide the spinner from assistive technology when nearby text already
     * names the activity.
     */
    decorative: PropTypes.bool,

    /**
     * Relative tempo: 1.0 is the state's own tempo, 2.0 twice as fast.
     * Mapped to upstream speed = rate. Leave unset to keep the default.
     */
    rate: PropTypes.number,
    /** Set to False to freeze the animation on its current frame. */
    playing: PropTypes.bool,
};

export default AiSpinnerSpinner;
