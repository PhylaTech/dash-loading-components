import React from 'react';
import PropTypes from 'prop-types';
import {StyleSheetManager} from 'styled-components';

// react-epic-spinners styles its root with styled.div, which forwards every prop
// to the DOM, so style-only props like animationDuration reach it and React warns.
// Style-only props are read by the stylesheet and not forwarded.
const STYLE_ONLY = new Set(['animationDuration', 'animationDelay', 'dotSize', 'dotsNum', 'borderWidth', 'outerWidth']);

export const Shield = ({children}) => (
    <StyleSheetManager shouldForwardProp={(prop) => !STYLE_ONLY.has(prop)}>{children}</StyleSheetManager>
);

Shield.propTypes = {children: PropTypes.node};
