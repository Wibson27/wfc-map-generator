"""
Wave module representing the superposition state of a grid cell.

In quantum mechanics, a wave function represents all possible states.
In WFC, a Wave represents all possible tiles that could exist at a position.
"""

from typing import Set, Optional
import random


class Wave:
    """
    Represents the superposition of possible tile states at a grid position.

    A Wave starts with all possible tiles and collapses to a single tile
    when observed/chosen. This is the quantum mechanics analogy in WFC.

    Attributes:
        possible_tiles: Set of tile IDs that could exist at this position
        collapsed: Whether this wave has been collapsed to a single tile
        collapsed_tile: The tile ID if collapsed, None otherwise

    Examples:
        >>> wave = Wave([0, 1, 2])  # Can be any of 3 tiles
        >>> wave.entropy  # 3 possible states
        3
        >>> wave.collapse(weights={0: 1.0, 1: 0.5, 2: 0.3})
        >>> wave.collapsed  # Now collapsed
        True
    """

    def __init__(self, possible_tiles: Set[int]) -> None:
        """
        Initialize a wave with possible tile states.

        Args:
            possible_tiles: Set of tile IDs that are initially possible

        Raises:
            ValueError: If possible_tiles is empty
        """
        if not possible_tiles:
            raise ValueError("Wave must have at least one possible tile")

        self.possible_tiles: Set[int] = set(possible_tiles)
        self.collapsed: bool = False
        self.collapsed_tile: Optional[int] = None

    @property
    def entropy(self) -> int:
        """
        Get the entropy (number of possible states).

        Lower entropy means fewer possibilities, making it a good candidate
        for the next collapse in the WFC algorithm.

        Returns:
            Number of possible tiles
        """
        return len(self.possible_tiles)

    def constrain(self, allowed_tiles: Set[int]) -> bool:
        """
        Constrain the wave by intersecting with allowed tiles.

        This is the "propagation" step in WFC where we eliminate
        impossible options based on neighbor constraints.

        Args:
            allowed_tiles: Set of tiles that are allowed

        Returns:
            True if the wave changed, False otherwise

        Raises:
            ValueError: If constraining results in zero possible tiles (contradiction)

        Examples:
            >>> wave = Wave({0, 1, 2})
            >>> wave.constrain({1, 2, 3})  # Remove tile 0
            True
            >>> wave.possible_tiles
            {1, 2}
        """
        if self.collapsed:
            return False

        old_size = len(self.possible_tiles)
        self.possible_tiles &= allowed_tiles

        if not self.possible_tiles:
            raise ValueError(
                "Contradiction: No possible tiles remain after constraining. "
                "This means the rules are too strict or incompatible."
            )

        return len(self.possible_tiles) < old_size

    def collapse(self, weights: dict[int, float], rng: Optional[random.Random] = None) -> int:
        """
        Collapse the wave to a single tile using weighted random selection.

        This is the "observation" step in WFC quantum analogy.

        Args:
            weights: Dictionary mapping tile IDs to selection weights
            rng: Random number generator (uses default if None)

        Returns:
            The chosen tile ID

        Raises:
            ValueError: If wave is already collapsed or has no possible tiles

        Examples:
            >>> wave = Wave({0, 1, 2})
            >>> tile_id = wave.collapse({0: 1.0, 1: 0.5, 2: 0.3})
            >>> wave.collapsed
            True
        """
        if self.collapsed:
            raise ValueError("Wave is already collapsed")

        if not self.possible_tiles:
            raise ValueError("Cannot collapse wave with no possible tiles")

        if rng is None:
            rng = random.Random()

        # Filter weights to only possible tiles
        valid_weights = {
            tile_id: weights.get(tile_id, 1.0)
            for tile_id in self.possible_tiles
        }

        # Weighted random choice
        tiles = list(valid_weights.keys())
        tile_weights = list(valid_weights.values())

        chosen_tile = rng.choices(tiles, weights=tile_weights, k=1)[0]

        # Collapse to the chosen tile
        self.collapsed = True
        self.collapsed_tile = chosen_tile
        self.possible_tiles = {chosen_tile}

        return chosen_tile

    def __repr__(self) -> str:
        """Return string representation for debugging."""
        if self.collapsed:
            return f"Wave(collapsed={self.collapsed_tile})"
        return f"Wave(entropy={self.entropy}, possible={sorted(self.possible_tiles)})"
