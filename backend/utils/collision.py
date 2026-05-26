"""
Collision Detection Utilities for CONTRA: HỒNG THỦY KÝ SINH.
AABB, circle, point, and ray collision functions.
"""

import math
from typing import Optional, Tuple


def aabb_collision(
    x1: float, y1: float, w1: float, h1: float,
    x2: float, y2: float, w2: float, h2: float,
) -> bool:
    """
    Axis-Aligned Bounding Box collision check.

    Args:
        x1, y1: Top-left of rect 1
        w1, h1: Width and height of rect 1
        x2, y2: Top-left of rect 2
        w2, h2: Width and height of rect 2

    Returns:
        True if rectangles overlap
    """
    return (
        x1 < x2 + w2 and
        x1 + w1 > x2 and
        y1 < y2 + h2 and
        y1 + h1 > y2
    )


def point_in_rect(
    px: float, py: float,
    rx: float, ry: float, rw: float, rh: float,
) -> bool:
    """
    Check if a point is inside a rectangle.

    Args:
        px, py: Point coordinates
        rx, ry: Rectangle top-left
        rw, rh: Rectangle dimensions

    Returns:
        True if point is inside
    """
    return rx <= px <= rx + rw and ry <= py <= ry + rh


def circle_collision(
    x1: float, y1: float, r1: float,
    x2: float, y2: float, r2: float,
) -> bool:
    """
    Circle-circle collision check.

    Args:
        x1, y1: Center of circle 1
        r1: Radius of circle 1
        x2, y2: Center of circle 2
        r2: Radius of circle 2

    Returns:
        True if circles overlap
    """
    dx = x2 - x1
    dy = y2 - y1
    dist_sq = dx * dx + dy * dy
    radius_sum = r1 + r2
    return dist_sq <= radius_sum * radius_sum


def rect_circle_collision(
    rx: float, ry: float, rw: float, rh: float,
    cx: float, cy: float, cr: float,
) -> bool:
    """
    Rectangle-circle collision check.

    Args:
        rx, ry: Rectangle top-left
        rw, rh: Rectangle dimensions
        cx, cy: Circle center
        cr: Circle radius

    Returns:
        True if rectangle and circle overlap
    """
    # Find closest point on rectangle to circle center
    closest_x = max(rx, min(cx, rx + rw))
    closest_y = max(ry, min(cy, ry + rh))

    # Check distance from closest point to circle center
    dx = cx - closest_x
    dy = cy - closest_y
    return (dx * dx + dy * dy) <= (cr * cr)


def ray_cast(
    ray_x: float, ray_y: float,
    ray_dir_x: float, ray_dir_y: float,
    rect_x: float, rect_y: float, rect_w: float, rect_h: float,
    max_distance: float = 1000.0,
) -> Optional[Tuple[float, float]]:
    """
    Simple ray-cast against a rectangle.

    Args:
        ray_x, ray_y: Ray origin
        ray_dir_x, ray_dir_y: Ray direction (should be normalized)
        rect_x, rect_y: Rectangle top-left
        rect_w, rect_h: Rectangle dimensions
        max_distance: Maximum ray distance

    Returns:
        (hit_x, hit_y) if ray hits, None if no hit
    """
    # Check ray against four edges of rectangle
    # Left edge
    if ray_dir_x != 0:
        t = (rect_x - ray_x) / ray_dir_x
        if t > 0 and t < max_distance:
            hit_y = ray_y + ray_dir_y * t
            if rect_y <= hit_y <= rect_y + rect_h:
                return (rect_x, hit_y)

    # Right edge
    if ray_dir_x != 0:
        t = (rect_x + rect_w - ray_x) / ray_dir_x
        if t > 0 and t < max_distance:
            hit_y = ray_y + ray_dir_y * t
            if rect_y <= hit_y <= rect_y + rect_h:
                return (rect_x + rect_w, hit_y)

    # Top edge
    if ray_dir_y != 0:
        t = (rect_y - ray_y) / ray_dir_y
        if t > 0 and t < max_distance:
            hit_x = ray_x + ray_dir_x * t
            if rect_x <= hit_x <= rect_x + rect_w:
                return (hit_x, rect_y)

    # Bottom edge
    if ray_dir_y != 0:
        t = (rect_y + rect_h - ray_y) / ray_dir_y
        if t > 0 and t < max_distance:
            hit_x = ray_x + ray_dir_x * t
            if rect_x <= hit_x <= rect_x + rect_w:
                return (hit_x, rect_y + rect_h)

    return None


def get_overlap(
    x1: float, y1: float, w1: float, h1: float,
    x2: float, y2: float, w2: float, h2: float,
) -> Optional[Tuple[float, float, float, float]]:
    """
    Get the overlapping region of two rectangles.

    Args:
        x1, y1, w1, h1: First rectangle
        x2, y2, w2, h2: Second rectangle

    Returns:
        (overlap_x, overlap_y, overlap_w, overlap_h) or None if no overlap
    """
    if not aabb_collision(x1, y1, w1, h1, x2, y2, w2, h2):
        return None

    ox = max(x1, x2)
    oy = max(y1, y2)
    ow = min(x1 + w1, x2 + w2) - ox
    oh = min(y1 + h1, y2 + h2) - oy

    return (ox, oy, ow, oh)