import React from 'react';
import PropTypes from 'prop-types';
import {Loader} from '@withicons/loaders/react';
// Statically imported so the production bundle carries them: upstream loads
// every style but `line` through a dynamic import, which would otherwise pull
// all 33 (~27 MB) into the build. webpack.config.js limits that import to
// `line`; the styles offered here are registered by these imports.
import '@withicons/loaders/styles/duo';
import '@withicons/loaders/styles/sketch';
import '@withicons/loaders/styles/pixel';
import {wrapperClass} from '../../contract';

/**
 * WithiconsLoader -- Dash wrapper for @withicons/loaders' illustrated SVG
 * loaders (a small picture in motion, drawn inline and animated with CSS).
 *
 * `rate` maps to upstream `speed` (both multiply the loader's own tempo) and
 * `playing` maps to `paused = !playing`. `color` is the ink; unset keeps
 * currentColor.
 */
const WithiconsLoader = (props) => {
    const {
        id, className, style,
        name, variant, size, color, speed, paused, label,
        rate, playing,
    } = props;

    const resolvedSpeed = speed !== undefined && speed !== null ? speed
        : (rate !== undefined && rate !== null ? rate : undefined);
    const resolvedPaused = paused !== undefined && paused !== null ? paused
        : (playing !== undefined && playing !== null ? !playing : undefined);

    return (
        <div id={id} className={wrapperClass(className, playing)} style={{width: 'fit-content', ...style}}>
            <Loader
                name={name}
                variant={variant}
                size={size}
                color={color || undefined}
                speed={resolvedSpeed}
                paused={resolvedPaused}
                label={label}
            />
        </div>
    );
};

WithiconsLoader.defaultProps = {name: 'spinner', variant: 'line', size: 48};

WithiconsLoader.propTypes = {
    /** The ID used to identify this component in Dash callbacks. */
    id: PropTypes.string,
    /** CSS class applied to the outer wrapper. */
    className: PropTypes.string,
    /** Inline styles applied to the outer wrapper. */
    style: PropTypes.object,

    /**
     * Which illustrated loader to draw, one of the 50 upstream names
     * (20 common, 20 creative, 10 festival), e.g. "spinner", "coffee",
     * "newton-cradle", "diya". Defaults to "spinner".
     */
    name: PropTypes.oneOf([
        'bars-equalizer', 'chat-typing', 'clock', 'dots-bounce', 'dots-typing',
        'dots-wave', 'download', 'grid-pulse', 'hourglass', 'orbit',
        'progress-bar', 'refresh', 'ring-dual', 'ripple', 'search-scan',
        'spinner', 'spinner-dots', 'spinner-spokes', 'square-flip', 'upload',
        'ai-sparkle', 'atom', 'battery-charge', 'blocks-stack', 'book',
        'bubbles', 'coffee', 'day-night', 'dna', 'fireflies',
        'gears', 'icon-morph', 'infinity', 'ink-drop', 'newton-cradle',
        'paper-plane', 'plant-grow', 'radar', 'rocket', 'shape-shift',
        'christmas-tree', 'confetti', 'crescent', 'diya', 'fireworks',
        'ghost', 'gift', 'hearts', 'lantern', 'snowfall',
    ]),
    /**
     * Art style. Upstream has 34; this build ships "line" (outlined, the
     * default), "duo", "sketch" and "pixel" to keep the bundle small.
     */
    variant: PropTypes.oneOf(['line', 'duo', 'sketch', 'pixel']),
    /** Square side in CSS pixels. Default 48. */
    size: PropTypes.number,
    /** Ink colour, any CSS colour. Unset keeps currentColor. */
    color: PropTypes.string,
    /**
     * Upstream tempo multiplier. 1 = as designed. Prefer `rate` for the
     * common contract; an explicit `speed` wins over `rate`.
     */
    speed: PropTypes.number,
    /**
     * Upstream pause flag. When `playing` is set and `paused` is not,
     * paused = !playing. An explicit `paused` wins.
     */
    paused: PropTypes.bool,
    /** Accessible name. Default "Loading"; an empty string marks it decorative. */
    label: PropTypes.string,

    /**
     * Relative tempo: 1.0 is the loader's own tempo, 2.0 twice as fast.
     * Mapped to upstream speed = rate. Leave unset to keep the default.
     */
    rate: PropTypes.number,
    /** Set to False to freeze the animation. */
    playing: PropTypes.bool,
};

export default WithiconsLoader;
