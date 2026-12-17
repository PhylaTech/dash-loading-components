import React from 'react';
import PropTypes from 'prop-types';
import {Spinner} from '@x-mesh/ai-spinner';
import {SPINNER_SETS} from '@x-mesh/ai-spinner/sets';
import {wrapperClass} from '../../contract';

/**
 * AiSpinnerSpinner -- Dash wrapper for @x-mesh/ai-spinner's canvas spinners.
 *
 * Upstream draws 72 style sets, each animating the same nine states, on a plain
 * 2D canvas. `set` and `state` are string props here (upstream takes the set as
 * an imported object); every set is bundled, so there is nothing to load.
 *
 * `rate` maps to upstream `speed` as: speed = rate. `playing` maps to
 * `paused = !playing`.
 */
const SETS = Object.fromEntries(SPINNER_SETS.map((s) => [s.id, s]));

const AiSpinnerSpinner = (props) => {
    const {
        id, className, style,
        set, state, size, theme, color, rate, playing, start_at, decorative, aria_label,
    } = props;

    const opts = {
        set: SETS[set],
        state: state || 'working',
        size,
        theme,
        color: color || undefined,
        speed: rate === null ? undefined : rate,
        paused: playing === undefined || playing === null ? undefined : !playing,
        startAt: start_at === null ? undefined : start_at,
        decorative,
        'aria-label': aria_label,
    };
    Object.keys(opts).forEach((key) => opts[key] === undefined && delete opts[key]);

    return (
        <div
            id={id}
            className={wrapperClass(className, playing)}
            style={{width: 'fit-content', ...style}}
        >
            <Spinner {...opts} />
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
     * Which of the 72 style sets to draw, by its id: "aura", "aurora", "bars",
     * "galaxy", "pulse" and so on (see `dlc.ai_spinner.SET_NAMES`). Defaults
     * to "matrix".
     */
    set: PropTypes.oneOf([
        'aura', 'aurora', 'bars', 'blob', 'bloom', 'bokeh', 'bounce', 'burst', 'cards',
        'cells', 'chain', 'cloth', 'coil', 'comet', 'confetti', 'dash', 'dial', 'domino',
        'drip', 'dust', 'eyes', 'facet', 'ferro', 'field', 'fizz', 'flame', 'flock',
        'fold', 'galaxy', 'glitch', 'globe', 'glyph', 'goo', 'gyro', 'halftone', 'halo',
        'harp', 'helix', 'hive', 'iso', 'jelly', 'kaleido', 'knot', 'marble', 'matrix',
        'mochi', 'moire', 'pendulum', 'plexus', 'pond', 'pulse', 'quad', 'radar', 'rev',
        'ribbon', 'ricochet', 'ridge', 'sand', 'shatter', 'smoke', 'spark', 'spiro',
        'sprout', 'stamp', 'strokes', 'swirl', 'tide', 'truchet', 'tunnel', 'twister',
        'wire', 'worm',
    ]),
    /**
     * What the AI is doing: "working", "searching", "solving", "listening",
     * "connecting", "weaving", "composing", "breathing" or "shaping".
     * Defaults to "working".
     */
    state: PropTypes.oneOf([
        'working', 'searching', 'solving', 'listening', 'connecting',
        'weaving', 'composing', 'breathing', 'shaping',
    ]),
    /**
     * Square canvas side in CSS pixels. Below 32 each set switches to its own
     * coarser compact design. Default 64.
     */
    size: PropTypes.number,
    /**
     * Ink when no `color` is given: "auto" uses the canvas's CSS `color` (so it
     * follows the page), "light" or "dark" pin it. Default "auto".
     */
    theme: PropTypes.oneOf(['auto', 'light', 'dark']),
    /** Any CSS color for the ink. Leave unset to follow `theme`. */
    color: PropTypes.string,
    /**
     * Relative tempo: 1.0 is the set's own tempo, 2.0 twice as fast.
     * Mapped to upstream speed = rate. Leave unset to keep the default.
     */
    rate: PropTypes.number,
    /** Set to False to freeze the animation on its current frame. */
    playing: PropTypes.bool,
    /**
     * Animation time in seconds shown while paused, and where playback resumes
     * from. Unset follows upstream's shared clock.
     */
    start_at: PropTypes.number,
    /** Hide the canvas from assistive tech when nearby text already names it. */
    decorative: PropTypes.bool,
    /** Accessible label on the canvas. Defaults to "Assistant is <state>". */
    aria_label: PropTypes.string,
};

export default AiSpinnerSpinner;
