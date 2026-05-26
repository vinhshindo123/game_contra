"""
Vector Math Utilities for CONTRA: HỒNG THỦY KÝ SINH.
2D vector calculations for movement, aiming, and physics.
"""

import math
from typing import Tuple


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """
    Calculate Euclidean distance between two points.

    Args:
        x1, y1: First point
        x2, y2: Second point

    Returns:
        Distance in pixels
    """
    dx = x2 - x1
    dy = y2 - y1
    return math.sqrt(dx * dx + dy * dy)


def normalize(x: float, y: float) -> Tuple[float, float]:
    """
    Normalize a 2D vector to unit length.

    Args:
        x, y: Vector components

    Returns:
        (nx, ny) normalized vector, or (1, 0) if zero vector
    """
    length = math.sqrt(x * x + y * y)
    if length == 0:
        return (1.0, 0.0)
    return (x / length, y / length)


def dot_product(x1: float, y1: float, x2: float, y2: float) -> float:
    """
    Calculate dot product of two vectors.

    Args:
        x1, y1: First vector
        x2, y2: Second vector

    Returns:
        Dot product value
    """
    return x1 * x2 + y1 * y2


def angle_between(x1: float, y1: float, x2: float, y2: float) -> float:
    """
    Calculate angle between two vectors in degrees.

    Args:
        x1, y1: First vector
        x2, y2: Second vector

    Returns:
        Angle in degrees (-180 to 180)
    """
    dot = dot_product(x1, y1, x2, y2)
    mag1 = math.sqrt(x1 * x1 + y1 * y1)
    mag2 = math.sqrt(x2 * x2 + y2 * y2)

    if mag1 == 0 or mag2 == 0:
        return 0.0

    cos_angle = max(-1.0, min(1.0, dot / (mag1 * mag2)))
    angle_rad = math.acos(cos_angle)
    angle_deg = math.degrees(angle_rad)

    # Determine sign using cross product
    cross = x1 * y2 - y1 * x2
    if cross < 0:
        angle_deg = -angle_deg

    return angle_deg


def lerp(a: float, b: float, t: float) -> float:
    """
    Linear interpolation between a and b.

    Args:
        a: Start value
        b: End value
        t: Interpolation factor (0-1)

    Returns:
        Interpolated value
    """
    return a + (b - a) * t


def clamp(value: float, min_val: float, max_val: float) -> float:
    """
    Clamp a value between min and max.

    Args:
        value: Input value
        min_val: Minimum bound
        max_val: Maximum bound

    Returns:
        Clamped value
    """
    return max(min_val, min(max_val, value))


def move_toward(current: float, target: float, max_delta: float) -> float:
    """
    Move a value toward target by at most max_delta.

    Args:
        current: Current value
        target: Target value
        max_delta: Maximum change

    Returns:
        New value
    """
    if abs(target - current) <= max_delta:
        return target
    return current + (max_delta if target > current else -max_delta)


def vector_from_angle(angle_degrees: float, magnitude: float = 1.0) -> Tuple[float, float]:
    """
    Create a unit vector from an angle.

    Args:
        angle_degrees: Angle in degrees (0 = right, 90 = up)
        magnitude: Vector length

    Returns:
        (vx, vy) vector
    """
    angle_rad = math.radians(angle_degrees)
    vx = math.cos(angle_rad) * magnitude
    vy = -math.sin(angle_rad) * magnitude  # Negative because screen Y is inverted
    return (vx, vy)


def angle_from_vector(x: float, y: float) -> float:
    """
    Get angle in degrees from a vector.

    Args:
        x, y: Vector components

    Returns:
        Angle in degrees (0 = right, 90 = up)
    """
    return math.degrees(math.atan2(-y, x))