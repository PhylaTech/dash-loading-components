import React from 'react';
import PropTypes from 'prop-types';
import {Orb} from '@yogesharc/thinking-orbs';
import {cube, octahedron, tetrahedron, torus} from '@yogesharc/thinking-orbs/shapes';
import {
    dashes, squares, crosses, mesh, halftone, lines, verticalLines,
} from '@yogesharc/thinking-orbs/renders';
import {wrapperClass} from '../../contract';

/**
 * AgentOrbsOrb -- Dash wrapper for @yogesharc/thinking-orbs' SVG agent-status
 * orbs (not the unrelated `thinking-orbs` package behind dlc.thinking_orbs).
 *
 * `rate` maps to upstream `speed` as: speed = rate (both multiply the orb's
 * own tempo). `playing` maps to `paused = !playing`. `color` is CSS `color` on
 * the wrapper: the orb draws in `currentColor`.
 *
 * Upstream takes `shape` and `render` as JS objects; here they are string
 * enums mapped to the imported objects. Custom shapes and renders are out of
 * scope. The objects are module constants, so the orb is not remounted on
 * every render.
 */
const SHAPES = {cube, octahedron, tetrahedron, torus};
const RENDERS = {
    dashes, squares, crosses, mesh, halftone, lines, verticalLines,
};

const AgentOrbsOrb = (props) => {
    const {
        id, className, style,
        state, variant, size, speed, paused, color, shape, render,
        density, dot_size, tilt, direction, label,
        rate, playing,
    } = props;

    const resolvedSpeed = speed !== undefined && speed !== null ? speed
        : (rate !== undefined && rate !== null ? rate : undefined);
    const resolvedPaused = paused !== undefined && paused !== null ? paused
        : (playing !== undefined && playing !== null ? !playing : undefined);

    const orb = {
        state,
        variant,
        size,
        speed: resolvedSpeed,
        paused: resolvedPaused,
        shape: SHAPES[shape],
        render: RENDERS[render],
        density,
        dotSize: dot_size,
        tilt,
        direction,
        label,
    };
    Object.keys(orb).forEach((key) => orb[key] === undefined && delete orb[key]);

    return (
        <div
            id={id}
            className={wrapperClass(className, playing)}
            style={{width: 'fit-content', lineHeight: 0, color: color || undefined, ...style}}
        >
            <Orb {...orb} />
        </div>
    );
};

AgentOrbsOrb.defaultProps = {};

AgentOrbsOrb.propTypes = {
    /** The ID used to identify this component in Dash callbacks. */
    id: PropTypes.string,
    /** CSS class applied to the outer wrapper. */
    className: PropTypes.string,
    /** Inline styles applied to the outer wrapper. */
    style: PropTypes.object,

    /**
     * What the agent is doing: "idle", "working", "reasoning", "searching",
     * "background", "using", "retrying", "compacting" or "waiting".
     * Defaults to "idle".
     */
    state: PropTypes.oneOf([
        'idle', 'working', 'reasoning', 'searching', 'background', 'using',
        'retrying', 'compacting', 'waiting',
    ]),
    /**
     * Which look of the state; "default" is the state's own. idle: blink.
     * working: gyro. reasoning: twins. searching: lighthouse. background:
     * spiral. retrying: surge. compacting: squeeze, fuse. using: tap, scroll,
     * type, zoom, snap, record. waiting has none.
     */
    variant: PropTypes.oneOf([
        'default', 'blink', 'gyro', 'twins', 'lighthouse', 'spiral', 'surge',
        'squeeze', 'fuse', 'tap', 'scroll', 'type', 'zoom', 'snap', 'record',
    ]),
    /** Width and height in px. Upstream tunes every orb to read at 20. Default 20. */
    size: PropTypes.number,
    /**
     * Upstream tempo multiplier: 1 is as designed. Prefer `rate` for the
     * common contract; an explicit `speed` wins over `rate`.
     */
    speed: PropTypes.number,
    /**
     * Upstream pause flag. When `playing` is set and `paused` is not,
     * paused = !playing. An explicit `paused` wins.
     */
    paused: PropTypes.bool,
    /**
     * Any CSS color for the orb. Upstream draws in `currentColor`, so unset
     * it inherits the text color of the page.
     */
    color: PropTypes.string,
    /**
     * The form the dots sit on: "sphere" (the default), "cube",
     * "octahedron", "tetrahedron" or "torus".
     */
    shape: PropTypes.oneOf(['sphere', 'cube', 'octahedron', 'tetrahedron', 'torus']),
    /**
     * How the dots are drawn: "circles" (the default), "dashes", "squares",
     * "crosses", "mesh", "halftone", "lines" or "verticalLines". Not every
     * state suits every shape or render.
     */
    render: PropTypes.oneOf([
        'circles', 'dashes', 'squares', 'crosses', 'mesh', 'halftone', 'lines',
        'verticalLines',
    ]),
    /** How many dots, as a multiple of the tuned count. 1 (default) is the tuned look. */
    density: PropTypes.number,
    /** How big each dot is, as a multiple of the tuned size. 1 (default) is the tuned look. */
    dot_size: PropTypes.number,
    /**
     * How far the orb is seen from above, in degrees: 0 side on, 90 straight
     * down. Upstream default 20. The flat renders (halftone, lines,
     * verticalLines) ignore it.
     */
    tilt: PropTypes.number,
    /**
     * Where the "using" state clicks, or which way its "scroll" variant
     * scrolls: "right", "up-right", "up", "up-left", "left", "down-left",
     * "down" or "down-right". Unset goes anywhere.
     */
    direction: PropTypes.oneOf([
        'right', 'up-right', 'up', 'up-left', 'left', 'down-left', 'down', 'down-right',
    ]),
    /** What screen readers announce, like "Thinking". Unset hides the orb from them. */
    label: PropTypes.string,

    /**
     * Relative tempo: 1.0 is the orb's own tempo, 2.0 twice as fast. Mapped
     * to upstream speed = rate. Leave unset to keep the default.
     */
    rate: PropTypes.number,
    /** Set to False to freeze the animation on its current frame. */
    playing: PropTypes.bool,
};

export default AgentOrbsOrb;
