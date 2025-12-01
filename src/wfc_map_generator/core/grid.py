"""
Grid module for managing the 2D wave function collapse grid.
"""

from typing import List, Set, Optional, Tuple
import numpy as np
from wfc_map_generator.core.wave import Wave


class Grid:
    """
    2D grid of wave functions for map generation.

    The Grid manages the spatial layout of waves and provides methods
    for accessing neighbors and finding the best cell to collapse next.

    Examples:
        >>> grid = Grid(width=10, height=10, possible_tiles={0, 1, 2})
        >>> x, y = grid.get_lowest_entropy_cell()
        >>> grid.get_wave(x, y).collapse(weights)
    """

    def __init__(self, width: int, height: int, possible_tiles: Set[int]) -> None:
        """
        Initialize a grid with all cells in superposition.

        Args:
            width: Grid width in tiles
            height: Grid height in tiles
            possible_tiles: Set of all possible tile IDs

        Raises:
            ValueError: If dimensions are invalid or no tiles provided
        """
        if width <= 0 or height <= 0:
            raise ValueError(f"Grid dimensions must be positive, got {width}x{height}")

        if not possible_tiles:
            raise ValueError("Must provide at least one possible tile")

        self.width = width
        self.height = height
        self._possible_tiles = set(possible_tiles)

        # Initialize grid with all cells in superposition
        self._grid: List[List[Wave]] = [
            [Wave(self._possible_tiles.copy()) for _ in range(width)]
            for _ in range(height)
        ]

        # Track collapsed cells for optimization
        self._collapsed_count = 0

    def get_wave(self, x: int, y: int) -> Wave:
        """
        Get the wave at a specific grid position.

        Args:
            x: X coordinate (0 to width-1)
            y: Y coordinate (0 to height-1)

        Returns:
            Wave at the specified position

        Raises:
            IndexError: If coordinates are out of bounds
        """
        if not self.is_valid_position(x, y):
            raise IndexError(f"Position ({x}, {y}) out of bounds for {self.width}x{self.height} grid")

        return self._grid[y][x]

    def is_valid_position(self, x: int, y: int) -> bool:
        """
        Check if a position is within grid bounds.

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            True if position is valid, False otherwise
        """
        return 0 <= x < self.width and 0 <= y < self.height

    def get_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        """
        Get valid neighbor positions (North, East, South, West).

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            List of (x, y) tuples for valid neighbors

        Examples:
            >>> neighbors = grid.get_neighbors(5, 5)
            >>> # Returns up to 4 neighbors in cardinal directions
        """
        neighbors = []
        # Order: North, East, South, West
        for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if self.is_valid_position(nx, ny):
                neighbors.append((nx, ny))
        return neighbors

    def get_lowest_entropy_cell(self) -> Optional[Tuple[int, int]]:
        """
        Find the uncollapsed cell with the lowest entropy.

        This is key to WFC: we always collapse the most constrained cell next,
        which propagates the most information through the system.

        Returns:
            (x, y) coordinates of lowest entropy cell, or None if all collapsed

        Examples:
            >>> x, y = grid.get_lowest_entropy_cell()
            >>> if x is not None:
            ...     grid.get_wave(x, y).collapse(weights)
        """
        min_entropy = float('inf')
        candidates: List[Tuple[int, int]] = []

        for y in range(self.height):
            for x in range(self.width):
                wave = self._grid[y][x]

                if not wave.collapsed:
                    entropy = wave.entropy

                    if entropy < min_entropy:
                        min_entropy = entropy
                        candidates = [(x, y)]
                    elif entropy == min_entropy:
                        candidates.append((x, y))

        if not candidates:
            return None

        # If multiple cells have same entropy, pick randomly for variety
        import random
        return random.choice(candidates)

    def is_fully_collapsed(self) -> bool:
        """
        Check if all cells in the grid are collapsed.

        Returns:
            True if generation is complete, False otherwise
        """
        return self._collapsed_count == self.width * self.height

    def collapse_cell(self, x: int, y: int, weights: dict[int, float]) -> int:
        """
        Collapse a specific cell to a single tile.

        Args:
            x: X coordinate
            y: Y coordinate
            weights: Tile weights for random selection

        Returns:
            The chosen tile ID

        Raises:
            ValueError: If cell is already collapsed
        """
        wave = self.get_wave(x, y)

        if wave.collapsed:
            raise ValueError(f"Cell ({x}, {y}) is already collapsed")

        tile_id = wave.collapse(weights)
        self._collapsed_count += 1

        return tile_id

    def to_array(self) -> np.ndarray:
        """
        Convert grid to numpy array of tile IDs.

        Returns:
            2D numpy array where each element is a tile ID or -1 if not collapsed

        Examples:
            >>> array = grid.to_array()
            >>> print(array)  # Shows current state of generation
        """
        result = np.full((self.height, self.width), -1, dtype=np.int32)

        for y in range(self.height):
            for x in range(self.width):
                wave = self._grid[y][x]
                if wave.collapsed and wave.collapsed_tile is not None:
                    result[y, x] = wave.collapsed_tile

        return result

    def get_progress(self) -> float:
        """
        Get generation progress as a percentage.

        Returns:
            Progress from 0.0 to 1.0

        Examples:
            >>> progress = grid.get_progress()
            >>> print(f"Generation {progress*100:.1f}% complete")
        """
        total_cells = self.width * self.height
        return self._collapsed_count / total_cells if total_cells > 0 else 0.0

    def __repr__(self) -> str:
        """Return string representation for debugging."""
        return (
            f"Grid({self.width}x{self.height}, "
            f"collapsed={self._collapsed_count}/{self.width*self.height})"
        )
