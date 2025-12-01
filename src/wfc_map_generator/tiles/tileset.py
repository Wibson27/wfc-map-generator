"""
TileSet module for managing collections of tiles and their adjacency rules.
"""

from typing import Dict, List, Optional
from wfc_map_generator.tiles.tile import Tile
from wfc_map_generator.tiles.rules import AdjacencyRules, Direction


class TileSet:
    """
    A collection of tiles with their adjacency rules.

    The TileSet is the complete definition of what can be generated,
    combining tile types with the constraints that govern their placement.

    Examples:
        >>> tileset = TileSet(name="Simple Terrain")
        >>> grass = Tile(id=0, name="Grass", color=(34, 139, 34))
        >>> tileset.add_tile(grass)
        >>> water = Tile(id=1, name="Water", color=(0, 105, 148))
        >>> tileset.add_tile(water)
        >>> tileset.rules.add_symmetric_rules(grass, grass)
        >>> tileset.rules.add_symmetric_rules(water, water)
    """

    def __init__(self, name: str = "Unnamed TileSet") -> None:
        """
        Initialize a new TileSet.

        Args:
            name: Human-readable name for this tileset
        """
        self.name = name
        self._tiles: Dict[int, Tile] = {}
        self.rules = AdjacencyRules()

    def add_tile(self, tile: Tile) -> None:
        """
        Add a tile to the tileset.

        Args:
            tile: Tile to add

        Raises:
            ValueError: If a tile with the same ID already exists
        """
        if tile.id in self._tiles:
            raise ValueError(
                f"Tile with ID {tile.id} already exists: {self._tiles[tile.id].name}"
            )
        self._tiles[tile.id] = tile

    def get_tile(self, tile_id: int) -> Optional[Tile]:
        """
        Get a tile by its ID.

        Args:
            tile_id: ID of the tile to retrieve

        Returns:
            Tile if found, None otherwise
        """
        return self._tiles.get(tile_id)

    def get_tile_by_name(self, name: str) -> Optional[Tile]:
        """
        Get a tile by its name.

        Args:
            name: Name of the tile to retrieve

        Returns:
            Tile if found, None otherwise
        """
        for tile in self._tiles.values():
            if tile.name == name:
                return tile
        return None

    @property
    def tiles(self) -> List[Tile]:
        """Get all tiles in the tileset."""
        return list(self._tiles.values())

    @property
    def tile_count(self) -> int:
        """Get the number of tiles in the tileset."""
        return len(self._tiles)

    def validate(self) -> List[str]:
        """
        Validate the tileset for consistency.

        Returns:
            List of validation error messages (empty if valid)

        Examples:
            >>> errors = tileset.validate()
            >>> if errors:
            ...     print("Tileset errors:", errors)
        """
        errors = []

        if not self._tiles:
            errors.append("TileSet is empty (no tiles defined)")
            return errors

        # Validate tile IDs are sequential starting from 0
        expected_ids = set(range(len(self._tiles)))
        actual_ids = set(self._tiles.keys())
        if expected_ids != actual_ids:
            errors.append(
                f"Tile IDs must be sequential from 0 to {len(self._tiles)-1}, "
                f"got {sorted(actual_ids)}"
            )

        # Validate rules reference existing tiles
        rule_errors = self.rules.validate_rules(self.tiles)
        errors.extend(rule_errors)

        # Check that all tiles have at least some valid placements
        for tile in self.tiles:
            has_valid_placement = False
            for direction in Direction:
                allowed = self.rules.get_allowed_neighbors(tile.id, direction)
                if allowed:
                    has_valid_placement = True
                    break

            if not has_valid_placement:
                errors.append(
                    f"Tile '{tile.name}' (ID {tile.id}) has no valid placements "
                    f"in any direction"
                )

        return errors

    def __repr__(self) -> str:
        """Return string representation of tileset."""
        return f"TileSet(name='{self.name}', tiles={self.tile_count})"

    def __str__(self) -> str:
        """Return human-readable description."""
        tile_names = ", ".join(t.name for t in self.tiles)
        return f"TileSet '{self.name}' with {self.tile_count} tiles: {tile_names}"
