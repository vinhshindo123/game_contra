"""
Helper Utilities for CONTRA: HỒNG THỦY KÝ SINH.
Miscellaneous utility functions used throughout the game.
"""

import random
import math
from typing import Any, List, Optional, Tuple, TypeVar

T = TypeVar("T")


def format_time(seconds: float) -> str:
    """
    Format seconds into MM:SS display.

    Args:
        seconds: Time in seconds

    Returns:
        Formatted string like "05:32"
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"


def format_time_detailed(seconds: float) -> str:
    """
    Format seconds into HH:MM:SS display.

    Args:
        seconds: Time in seconds

    Returns:
        Formatted string like "01:05:32"
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def clamp_value(value: float, min_val: float, max_val: float) -> float:
    """
    Clamp a value between min and max.

    Args:
        value: Input value
        min_val: Minimum
        max_val: Maximum

    Returns:
        Clamped value
    """
    return max(min_val, min(max_val, value))


def random_range(min_val: float, max_val: float) -> float:
    """
    Get a random float in a range.

    Args:
        min_val: Minimum value
        max_val: Maximum value

    Returns:
        Random float between min and max
    """
    return random.uniform(min_val, max_val)


def random_int_range(min_val: int, max_val: int) -> int:
    """
    Get a random integer in a range (inclusive).

    Args:
        min_val: Minimum value
        max_val: Maximum value

    Returns:
        Random integer between min and max
    """
    return random.randint(min_val, max_val)


def weighted_random(choices: List[Tuple[T, float]]) -> Optional[T]:
    """
    Weighted random selection from a list of (item, weight) tuples.

    Args:
        choices: List of (item, weight) pairs

    Returns:
        Selected item or None if list is empty
    """
    if not choices:
        return None

    total_weight = sum(weight for _, weight in choices)
    if total_weight <= 0:
        return None

    roll = random.uniform(0, total_weight)
    cumulative = 0.0

    for item, weight in choices:
        cumulative += weight
        if roll <= cumulative:
            return item

    return choices[-1][0]  # Fallback to last item


def chance(percentage: float) -> bool:
    """
    Roll a percentage chance.

    Args:
        percentage: Chance percentage (0-100)

    Returns:
        True if the roll succeeded
    """
    return random.random() < (percentage / 100.0)


def remap(
    value: float,
    old_min: float,
    old_max: float,
    new_min: float,
    new_max: float,
) -> float:
    """
    Remap a value from one range to another.

    Args:
        value: Input value
        old_min, old_max: Original range
        new_min, new_max: Target range

    Returns:
        Remapped value
    """
    if old_max == old_min:
        return new_min

    normalized = (value - old_min) / (old_max - old_min)
    return new_min + normalized * (new_max - new_min)


def ease_in_out(t: float) -> float:
    """
    Smooth ease-in-out function.

    Args:
        t: Input value (0-1)

    Returns:
        Eased value
    """
    return 3 * t * t - 2 * t * t * t


def oscillate(timer: float, frequency: float, amplitude: float = 1.0) -> float:
    """
    Smooth oscillation using sine wave.

    Args:
        timer: Current time
        frequency: Oscillations per second
        amplitude: Wave amplitude

    Returns:
        Current wave value
    """
    return math.sin(timer * frequency * 2 * math.pi) * amplitude


def safe_divide(a: float, b: float, default: float = 0.0) -> float:
    """
    Safe division that returns default if dividing by zero.

    Args:
        a: Numerator
        b: Denominator
        default: Return value if b is 0

    Returns:
        Division result or default
    """
    return a / b if b != 0 else default


def truncate_string(s: str, max_length: int, suffix: str = "...") -> str:
    """
    Truncate a string to max length.

    Args:
        s: Input string
        max_length: Maximum length
        suffix: Suffix to append if truncated

    Returns:
        Truncated string
    """
    if len(s) <= max_length:
        return s
    return s[:max_length - len(suffix)] + suffix


def generate_id(prefix: str = "", length: int = 8) -> str:
    """
    Generate a random ID string.

    Args:
        prefix: Prefix for the ID
        length: Length of random part

    Returns:
        Generated ID
    """
    import string
    chars = string.ascii_letters + string.digits
    random_part = "".join(random.choice(chars) for _ in range(length))
    return f"{prefix}{random_part}" if prefix else random_part