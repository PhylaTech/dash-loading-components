"""Namespace for dlc.robot_heads -- animated canvas robot heads from robot-heads.

``RobotHead`` is a glossy TV-headed robot whose LED-matrix face shows what an
agent is doing. Four ``shape`` values and nine ``state`` values, drawn on a
plain 2D canvas. The head draws past its ``size`` box (hops, antenna glow,
floor shadow), so leave headroom around it.

Usage::

    import dash_loading_components as dlc

    dlc.robot_heads.RobotHead(state="thinking", shape="hexagon", size=160)
    dlc.robot_heads.RobotHead(state="happy", color="#16a34a", interactive=False)
"""

from ..RobotHeadsRobotHead import RobotHeadsRobotHead as RobotHead

ROBOT_HEAD_SHAPES = ["rectangle", "square", "circle", "hexagon"]
ROBOT_HEAD_STATES = [
    "idle", "thinking", "searching", "listening", "speaking",
    "working", "happy", "error", "sleeping",
]

__all__ = ["RobotHead", "ROBOT_HEAD_SHAPES", "ROBOT_HEAD_STATES"]
