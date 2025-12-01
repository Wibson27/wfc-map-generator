"""
Tile module for representing individual map elements.

A Tile represents a single type of terrain or object that can be placed on the map.
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Tile:
    """
    Represents a single tile type in the map generation system.

    Attributes:
        id: Unique identifier for the tile type
        name: Human-readable name (e.g., "Grass", "Water", "Road")
        color: RGB color tuple for visualization (0-255 range)
        weight: Probability weight for random selection (higher = more common)

    Examples:
        >>> grass = Tile(id=0, name="Grass", color=(34, 139, 34), weight=1.0)
        >>> water = Tile(id=1, name="Water", color=(0, 105, 148), weight=0.5)
    """

    id: int
    name: str
    color: Tuple[int, int, int]
    weight: float = 1.0

    def __post_init__(self) -> None:
        """
        Validate tile attributes after initialization.

        Raises:
            ValueError: If color values are out of range or weight is negative
        """
        if not all(0 <= c <= 255 for c in self.color):
            raise ValueError(f"Color values must be in range 0-255, got {self.color}")

        if self.weight < 0:
            raise ValueError(f"Weight must be non-negative, got {self.weight}")

        if len(self.color) != 3:
            raise ValueError(f"Color must be RGB tuple, got {self.color}")

    def __str__(self) -> str:
        """Return string representation of tile."""
        return f"Tile({self.name})"

    def __repr__(self) -> str:
        """Return detailed string representation for debugging."""
        return f"Tile(id={self.id}, name='{self.name}', color={self.color}, weight={self.weight})"
