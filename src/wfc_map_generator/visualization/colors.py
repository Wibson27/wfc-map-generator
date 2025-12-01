"""
Color utilities for visualization.
"""

from typing import Tuple

# Predefined color palette for common terrain types
TERRAIN_COLORS = {
    "grass": (34, 139, 34),
    "water": (0, 105, 148),
    "sand": (194, 178, 128),
    "dirt": (139, 69, 19),
    "stone": (128, 128, 128),
    "road": (64, 64, 64),
    "forest": (0, 100, 0),
    "snow": (255, 250, 250),
    "lava": (207, 16, 32),
    "ice": (175, 238, 238),
}

# UI colors
UI_COLORS = {
    "background": (20, 20, 20),
    "text": (255, 255, 255),
    "border": (100, 100, 100),
    "highlight": (255, 255, 0),
    "uncollapsed": (50, 50, 50),
}


def lerp_color(
    color1: Tuple[int, int, int],
    color2: Tuple[int, int, int],
    t: float
) -> Tuple[int, int, int]:
    """
    Linear interpolation between two colors.

    Args:
        color1: Starting color (R, G, B)
        color2: Ending color (R, G, B)
        t: Interpolation factor (0.0 to 1.0)

    Returns:
        Interpolated color (R, G, B)

    Examples:
        >>> lerp_color((0, 0, 0), (255, 255, 255), 0.5)
        (127, 127, 127)
    """
    t = max(0.0, min(1.0, t))  # Clamp to [0, 1]
    return (
        int(color1[0] + (color2[0] - color1[0]) * t),
        int(color1[1] + (color2[1] - color1[1]) * t),
        int(color1[2] + (color2[2] - color1[2]) * t),
    )


def darken_color(color: Tuple[int, int, int], factor: float) -> Tuple[int, int, int]:
    """
    Darken a color by a factor.

    Args:
        color: Original color (R, G, B)
        factor: Darkening factor (0.0 = black, 1.0 = unchanged)

    Returns:
        Darkened color (R, G, B)

    Examples:
        >>> darken_color((255, 255, 255), 0.5)
        (127, 127, 127)
    """
    factor = max(0.0, min(1.0, factor))
    return (
        int(color[0] * factor),
        int(color[1] * factor),
        int(color[2] * factor),
    )


def lighten_color(color: Tuple[int, int, int], factor: float) -> Tuple[int, int, int]:
    """
    Lighten a color by a factor.

    Args:
        color: Original color (R, G, B)
        factor: Lightening factor (0.0 = unchanged, 1.0 = white)

    Returns:
        Lightened color (R, G, B)

    Examples:
        >>> lighten_color((0, 0, 0), 0.5)
        (127, 127, 127)
    """
    return lerp_color(color, (255, 255, 255), factor)
