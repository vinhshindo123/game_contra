"""
Utilities module for CONTRA: HỒNG THỦY KÝ SINH.
Helper functions for math, collision, logging, and general utilities.
"""

from backend.utils.vector_math import (
    distance,
    normalize,
    dot_product,
    angle_between,
    lerp,
    clamp,
)
from backend.utils.collision import (
    aabb_collision,
    point_in_rect,
    circle_collision,
    ray_cast,
)
from backend.utils.logger import setup_logging, get_logger
from backend.utils.helpers import (
    format_time,
    clamp_value,
    random_range,
    weighted_random,
)

__all__ = [
    # Vector math
    "distance",
    "normalize",
    "dot_product",
    "angle_between",
    "lerp",
    "clamp",
    # Collision
    "aabb_collision",
    "point_in_rect",
    "circle_collision",
    "ray_cast",
    # Logger
    "setup_logging",
    "get_logger",
    # Helpers
    "format_time",
    "clamp_value",
    "random_range",
    "weighted_random",
]