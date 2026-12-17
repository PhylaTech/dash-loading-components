import React from 'react';
import PropTypes from 'prop-types';
import {Morph} from '@withicons/loaders/react';
import '@withicons/loaders/styles/duo';
import '@withicons/loaders/styles/sketch';
import '@withicons/loaders/styles/pixel';
import {wrapperClass} from '../../contract';

/**
 * WithiconsMorph -- Dash wrapper for @withicons/loaders' Morph: one looping
 * SVG that turns each item into the next while something loads.
 *
 * A plain item name is a library icon that upstream fetches at runtime from
 * cdn.jsdelivr.net (the icons are not in the bundle). "loader:<name>" puts one
 * of the bundled loaders in the chain and needs no network.
 * `rate` maps to upstream `speed`; `playing` to `paused = !playing`.
 */
const WithiconsMorph = (props) => {
    const {
        id, className, style,
        items, effect, hold, variant, size, color, speed, paused, label,
        rate, playing,
    } = props;

    const resolvedSpeed = speed !== undefined && speed !== null ? speed
        : (rate !== undefined && rate !== null ? rate : undefined);
    const resolvedPaused = paused !== undefined && paused !== null ? paused
        : (playing !== undefined && playing !== null ? !playing : undefined);

    return (
        <div id={id} className={wrapperClass(className, playing)} style={{width: 'fit-content', ...style}}>
            <Morph
                items={items}
                effect={effect}
                hold={hold}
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

WithiconsMorph.defaultProps = {
    items: ['file', 'cloud-upload', 'check-circle'],
    effect: 'bloom',
    variant: 'line',
    size: 48,
};

WithiconsMorph.propTypes = {
    /** The ID used to identify this component in Dash callbacks. */
    id: PropTypes.string,
    /** CSS class applied to the outer wrapper. */
    className: PropTypes.string,
    /** Inline styles applied to the outer wrapper. */
    style: PropTypes.object,

    /**
     * The sequence, as a list of strings (or one comma-separated string). A
     * plain name such as "file" or "cloud-upload" is a library icon, fetched
     * at runtime from cdn.jsdelivr.net. "loader:<name>" (e.g.
     * "loader:spinner") puts a bundled loader in the chain, offline.
     */
    items: PropTypes.oneOfType([PropTypes.arrayOf(PropTypes.string), PropTypes.string]),
    /** How one item turns into the next. Default "bloom". */
    effect: PropTypes.oneOf([
        'bloom', 'spin', 'flip', 'slide-up', 'slide-left', 'drop', 'zoom', 'fade',
    ]),
    /** Seconds each item is held before the next turn. Upstream default if unset. */
    hold: PropTypes.number,
    /** Art style: "line" (default), "duo", "sketch" or "pixel". */
    variant: PropTypes.oneOf(['line', 'duo', 'sketch', 'pixel']),
    /** Square side in CSS pixels. Default 48. */
    size: PropTypes.number,
    /** Ink colour, any CSS colour. Unset keeps currentColor. */
    color: PropTypes.string,
    /** Upstream tempo multiplier. An explicit `speed` wins over `rate`. */
    speed: PropTypes.number,
    /** Upstream pause flag. An explicit `paused` wins over `playing`. */
    paused: PropTypes.bool,
    /** Accessible name. Default "Loading"; an empty string marks it decorative. */
    label: PropTypes.string,

    /** Relative tempo: 1.0 as designed, 2.0 twice as fast. Mapped to upstream speed. */
    rate: PropTypes.number,
    /** Set to False to freeze the animation. */
    playing: PropTypes.bool,
};

export default WithiconsMorph;
