"""
Adjacency rules for tile placement constraints.

Defines which tiles can be placed next to each other in different directions.
"""

from enum import Enum
from typing import Dict, Set, List
from wfc_map_generator.tiles.tile import Tile


class Direction(Enum):
    """Cardinal directions for tile adjacency."""

    NORTH = (0, -1)
    EAST = (1, 0)
    SOUTH = (0, 1)
    WEST = (-1, 0)

    @property
    def opposite(self) -> "Direction":
        """Get the opposite direction."""
        opposites = {
            Direction.NORTH: Direction.SOUTH,
            Direction.SOUTH: Direction.NORTH,
            Direction.EAST: Direction.WEST,
            Direction.WEST: Direction.EAST,
        }
        return opposites[self]


class AdjacencyRules:
    """
    Manages adjacency constraints between tiles.

    The rules define which tiles can be placed next to each other in each direction.
    This is the core constraint system that makes WFC work.

    Examples:
        >>> rules = AdjacencyRules()
        >>> rules.add_rule(grass, Direction.NORTH, water)  # Grass can have water to the north
        >>> rules.can_place(grass, Direction.NORTH, water)
        True
    """

    def __init__(self) -> None:
        """Initialize empty adjacency rules."""
        # Dict structure: {tile_id: {Direction: {allowed_tile_ids}}}
        self._rules: Dict[int, Dict[Direction, Set[int]]] = {}

    def add_rule(self, tile: Tile, direction: Direction, allowed_neighbor: Tile) -> None:
        """
        Add an adjacency rule allowing a specific tile placement.

        Args:
            tile: The source tile
            direction: Direction to the neighbor
            allowed_neighbor: Tile that can be placed in that direction

        Examples:
            >>> rules.add_rule(grass, Direction.NORTH, water)
        """
        if tile.id not in self._rules:
            self._rules[tile.id] = {d: set() for d in Direction}

        self._rules[tile.id][direction].add(allowed_neighbor.id)

    def add_bidirectional_rule(
        self, tile1: Tile, tile2: Tile, direction: Direction
    ) -> None:
        """
        Add a bidirectional adjacency rule.

        This is a convenience method that adds rules in both directions.

        Args:
            tile1: First tile
            tile2: Second tile
            direction: Direction from tile1 to tile2

        Examples:
            >>> rules.add_bidirectional_rule(grass, grass, Direction.NORTH)
            >>> # Grass can have grass to the north, and vice versa
        """
        self.add_rule(tile1, direction, tile2)
        self.add_rule(tile2, direction.opposite, tile1)

    def add_symmetric_rules(self, tile1: Tile, tile2: Tile) -> None:
        """
        Add symmetric rules allowing tiles to be adjacent in all directions.

        Args:
            tile1: First tile
            tile2: Second tile

        Examples:
            >>> rules.add_symmetric_rules(grass, dirt)
            >>> # Grass and dirt can be adjacent in any direction
        """
        for direction in Direction:
            self.add_bidirectional_rule(tile1, tile2, direction)

    def get_allowed_neighbors(self, tile_id: int, direction: Direction) -> Set[int]:
        """
        Get all tile IDs that can be placed in a specific direction from a tile.

        Args:
            tile_id: ID of the source tile
            direction: Direction to check

        Returns:
            Set of allowed tile IDs in that direction

        Examples:
            >>> allowed = rules.get_allowed_neighbors(grass.id, Direction.NORTH)
        """
        if tile_id not in self._rules:
            return set()
        return self._rules[tile_id][direction].copy()

    def can_place(self, tile_id: int, direction: Direction, neighbor_id: int) -> bool:
        """
        Check if a specific tile can be placed next to another.

        Args:
            tile_id: ID of the source tile
            direction: Direction to the neighbor
            neighbor_id: ID of the potential neighbor tile

        Returns:
            True if the placement is allowed, False otherwise

        Examples:
            >>> rules.can_place(grass.id, Direction.NORTH, water.id)
            True
        """
        if tile_id not in self._rules:
            return False
        return neighbor_id in self._rules[tile_id][direction]

    def validate_rules(self, tiles: List[Tile]) -> List[str]:
        """
        Validate that rules are consistent and complete.

        Args:
            tiles: List of all tiles in the tileset

        Returns:
            List of validation error messages (empty if valid)

        Examples:
            >>> errors = rules.validate_rules([grass, water, road])
            >>> if errors:
            ...     print("Invalid rules:", errors)
        """
        errors = []
        tile_ids = {tile.id for tile in tiles}

        for tile_id, directions in self._rules.items():
            if tile_id not in tile_ids:
                errors.append(f"Rule references non-existent tile ID: {tile_id}")

            for direction, allowed_neighbors in directions.items():
                for neighbor_id in allowed_neighbors:
                    if neighbor_id not in tile_ids:
                        errors.append(
                            f"Tile {tile_id} references non-existent neighbor {neighbor_id}"
                        )

        return errors

    def __repr__(self) -> str:
        """Return string representation of rules."""
        return f"AdjacencyRules(tiles={len(self._rules)})"
