import React from 'react';
import PropTypes from 'prop-types';
import {AsciiSkeleton} from 'ascii-reveal';

const isSet = (value) => value !== undefined && value !== null;

/**
 * AsciiRevealSkeleton -- Dash wrapper for ascii-reveal's `AsciiSkeleton`: a
 * placeholder drawn in glyphs that reserves the space content will take.
 * Plain HTML and CSS with a shimmer band swept across it on a small canvas.
 *
 * `lines` and `widths` shape a paragraph; `rows`, `width`, `height` and
 * `circle` make a block for an image or an avatar. `color` is CSS `color`:
 * the glyphs paint in `currentColor`. Use it on its own, or as the first
 * content of a dlc.ascii_reveal.Reveal, which leaves it alone and decodes
 * whatever replaces it.
 */
const AsciiRevealSkeleton = (props) => {
    const {
        id, className, style,
        variant, lines, widths, rows, width, height, circle, seed, animate, color,
    } = props;

    const skeleton = {variant, lines, widths, rows, width, height, circle, seed, animate};
    // Upstream fills its defaults by destructuring, which null defeats.
    Object.keys(skeleton).forEach((key) => isSet(skeleton[key]) || delete skeleton[key]);

    return (
        <AsciiSkeleton
            id={id}
            className={className}
            // Upstream sizes the shimmer's canvas to the skeleton once and only
            // measures again while it is on screen, so one laid out narrower
            // later, below the fold, keeps a canvas wider than itself. Clipped,
            // that cannot widen the page.
            style={{overflow: 'hidden', ...(color ? {color} : null), ...style}}
            {...skeleton}
        />
    );
};

AsciiRevealSkeleton.defaultProps = {};

AsciiRevealSkeleton.propTypes = {
    /** The ID used to identify this component in Dash callbacks. */
    id: PropTypes.string,
    /** CSS class applied to the skeleton. */
    className: PropTypes.string,
    /** Inline styles applied to the skeleton. */
    style: PropTypes.object,

    /**
     * Glyph style: "dither" (shaded blocks, the default), "scan" (dots with a
     * band of dense glyphs, matching the "decode" reveal), "braille" (fine
     * dots) or "terminal" (0s and 1s lit in `--ascii-accent`).
     */
    variant: PropTypes.oneOf(['dither', 'scan', 'braille', 'terminal']),
    /** How many text lines to draw. Default 3. */
    lines: PropTypes.number,
    /**
     * Line widths, cycled: CSS lengths or pixel numbers. Defaults to a
     * natural paragraph shape (100%, 94%, 72%, 88%, 60%).
     */
    widths: PropTypes.arrayOf(PropTypes.oneOfType([PropTypes.string, PropTypes.number])),
    /**
     * Draw one block of this many glyph rows (an image, avatar or chart)
     * instead of text lines.
     */
    rows: PropTypes.number,
    /** Block width, a CSS length or pixels. Used with `rows`. */
    width: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
    /** Block height, a CSS length or pixels. Used with `rows`. */
    height: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
    /** Round the block, for an avatar. */
    circle: PropTypes.bool,
    /** Seed for the glyph pattern, so neighbouring skeletons differ. Default 1. */
    seed: PropTypes.number,
    /**
     * False drops the shimmer and leaves a still pattern, the cheapest
     * option for long lists. Default True.
     */
    animate: PropTypes.bool,
    /**
     * Any CSS color for the glyphs. Unset, they take `--ascii-skeleton` or
     * the text color of the page.
     */
    color: PropTypes.string,
};

export default AsciiRevealSkeleton;
