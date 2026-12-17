import React from 'react';
import PropTypes from 'prop-types';
import {RobotHead} from 'robot-heads';
import {wrapperClass} from '../../contract';

/**
 * RobotHeadsRobotHead -- Dash wrapper for robot-heads' glossy canvas robot.
 *
 * `rate` maps to upstream `speed` as: speed = rate (both multiply every
 * animation). `playing` maps to `paused = !playing`.
 *
 * The canvas reaches past the `size` box (hops, antenna glow, floor shadow),
 * so the wrapper must not clip it and neighbours need headroom.
 */
const RobotHeadsRobotHead = (props) => {
    const {
        id, className, style,
        shape, state, size, color, trim_color, screen_color, speed, paused,
        interactive, antenna, floor_shadow, seed, aria_label,
        rate, playing,
    } = props;

    const resolvedSpeed = speed !== undefined && speed !== null ? speed
        : (rate !== undefined && rate !== null ? rate : undefined);
    const resolvedPaused = paused !== undefined && paused !== null ? paused
        : (playing !== undefined && playing !== null ? !playing : undefined);

    const head = {
        shape,
        state,
        size,
        color: color || undefined,
        trimColor: trim_color || undefined,
        screenColor: screen_color || undefined,
        speed: resolvedSpeed,
        paused: resolvedPaused,
        interactive,
        antenna,
        floorShadow: floor_shadow,
        seed,
        'aria-label': aria_label || undefined,
    };
    Object.keys(head).forEach((key) => head[key] === undefined && delete head[key]);

    return (
        <div
            id={id}
            className={wrapperClass(className, playing)}
            style={{width: 'fit-content', ...style}}
        >
            <RobotHead {...head} />
        </div>
    );
};

RobotHeadsRobotHead.defaultProps = {};

RobotHeadsRobotHead.propTypes = {
    /** The ID used to identify this component in Dash callbacks. */
    id: PropTypes.string,
    /** CSS class applied to the outer wrapper. */
    className: PropTypes.string,
    /** Inline styles applied to the outer wrapper. */
    style: PropTypes.object,

    /**
     * The head's outline: "rectangle", "square", "circle" or "hexagon".
     * Defaults to "rectangle".
     */
    shape: PropTypes.oneOf(['rectangle', 'square', 'circle', 'hexagon']),
    /**
     * What the robot is doing: "idle", "thinking", "searching", "listening",
     * "speaking", "working", "happy", "error" or "sleeping". Each has its own
     * face, motion and antenna light; switching plays a short glitch and
     * cross-fade. Defaults to "idle".
     */
    state: PropTypes.oneOf([
        'idle', 'thinking', 'searching', 'listening', 'speaking',
        'working', 'happy', 'error', 'sleeping',
    ]),
    /**
     * The box the robot rests in, in CSS pixels. Hops, the antenna glow and
     * the floor shadow draw past it. Default 160.
     */
    size: PropTypes.number,
    /** Colour of the shell. Unset keeps upstream's glossy blue. */
    color: PropTypes.string,
    /** Colour of the ears and the antenna collar. Unset keeps pale steel. */
    trim_color: PropTypes.string,
    /** Colour of the LEDs on the screen. Unset keeps a cool white. */
    screen_color: PropTypes.string,
    /**
     * Upstream tempo multiplier on every animation. 1 = normal. Prefer `rate`
     * for the common contract; an explicit `speed` wins over `rate`.
     */
    speed: PropTypes.number,
    /**
     * Upstream pause flag. When `playing` is set and `paused` is not,
     * paused = !playing. An explicit `paused` wins.
     */
    paused: PropTypes.bool,
    /**
     * Follow the pointer with the eyes and head, and hop and spin on a click.
     * Default true.
     */
    interactive: PropTypes.bool,
    /**
     * Show the antenna stem and its light. Turn it off for small sizes: the
     * head then grows to fill the room. Default true.
     */
    antenna: PropTypes.bool,
    /** Draw the soft shadow on the floor under the head. Default true. */
    floor_shadow: PropTypes.bool,
    /**
     * 0 to 1. Offsets the blinks and glances so a row of heads does not move
     * in unison.
     */
    seed: PropTypes.number,
    /**
     * Accessible label on the canvas. Defaults to upstream's state-named
     * label.
     */
    aria_label: PropTypes.string,

    /**
     * Relative tempo: 1.0 is normal, 2.0 twice as fast. Mapped to upstream
     * speed = rate. Leave unset to keep the default.
     */
    rate: PropTypes.number,
    /** Set to False to freeze the animation on its current frame. */
    playing: PropTypes.bool,
};

export default RobotHeadsRobotHead;
