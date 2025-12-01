"""
Pytest configuration and shared fixtures for testing.
"""

import pytest
from typing import Set

from wfc_map_generator.tiles.tile import Tile
from wfc_map_generator.tiles.tileset import TileSet
from wfc_map_generator.tiles.rules import Direction


@pytest.fixture
def simple_tiles():
    """Create a simple set of test tiles."""
    return [
        Tile(id=0, name="Grass", color=(34, 139, 34), weight=1.0),
        Tile(id=1, name="Water", color=(0, 105, 148), weight=0.5),
        Tile(id=2, name="Sand", color=(194, 178, 128), weight=0.8),
    ]


@pytest.fixture
def simple_tileset(simple_tiles):
    """Create a simple valid tileset for testing."""
    tileset = TileSet(name="Test Tileset")

    for tile in simple_tiles:
        tileset.add_tile(tile)

    # Add rules: all tiles can be adjacent to themselves
    for tile in simple_tiles:
        tileset.rules.add_symmetric_rules(tile, tile)

    # Grass and sand can be adjacent
    tileset.rules.add_symmetric_rules(simple_tiles[0], simple_tiles[2])

    # Sand and water can be adjacent
    tileset.rules.add_symmetric_rules(simple_tiles[2], simple_tiles[1])

    return tileset


@pytest.fixture
def tile_ids_set():
    """Create a set of tile IDs for testing."""
    return {0, 1, 2}
