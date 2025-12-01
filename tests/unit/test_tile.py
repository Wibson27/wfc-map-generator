"""
Unit tests for Tile class.
"""

import pytest
from wfc_map_generator.tiles.tile import Tile


class TestTileCreation:
    """Test tile creation and validation."""

    def test_create_valid_tile(self):
        """Test creating a valid tile."""
        tile = Tile(id=0, name="Grass", color=(34, 139, 34), weight=1.0)

        assert tile.id == 0
        assert tile.name == "Grass"
        assert tile.color == (34, 139, 34)
        assert tile.weight == 1.0

    def test_create_tile_with_default_weight(self):
        """Test that weight defaults to 1.0."""
        tile = Tile(id=0, name="Grass", color=(34, 139, 34))
        assert tile.weight == 1.0

    def test_invalid_color_range(self):
        """Test that invalid color values raise ValueError."""
        with pytest.raises(ValueError, match="Color values must be in range"):
            Tile(id=0, name="Invalid", color=(256, 0, 0))

        with pytest.raises(ValueError, match="Color values must be in range"):
            Tile(id=0, name="Invalid", color=(0, -1, 0))

    def test_invalid_color_length(self):
        """Test that invalid color tuple length raises ValueError."""
        with pytest.raises(ValueError, match="Color must be RGB tuple"):
            Tile(id=0, name="Invalid", color=(0, 0))

    def test_negative_weight(self):
        """Test that negative weight raises ValueError."""
        with pytest.raises(ValueError, match="Weight must be non-negative"):
            Tile(id=0, name="Invalid", color=(0, 0, 0), weight=-1.0)


class TestTileRepresentation:
    """Test tile string representations."""

    def test_str_representation(self):
        """Test __str__ method."""
        tile = Tile(id=0, name="Grass", color=(34, 139, 34))
        assert str(tile) == "Tile(Grass)"

    def test_repr_representation(self):
        """Test __repr__ method."""
        tile = Tile(id=0, name="Grass", color=(34, 139, 34), weight=1.0)
        repr_str = repr(tile)

        assert "Tile" in repr_str
        assert "id=0" in repr_str
        assert "name='Grass'" in repr_str
        assert "color=(34, 139, 34)" in repr_str
        assert "weight=1.0" in repr_str


class TestTileEquality:
    """Test tile equality and hashing."""

    def test_tiles_are_immutable(self):
        """Test that tiles are frozen dataclasses (immutable)."""
        tile = Tile(id=0, name="Grass", color=(34, 139, 34))

        with pytest.raises(Exception):  # FrozenInstanceError
            tile.id = 1

    def test_tile_equality(self):
        """Test that identical tiles are equal."""
        tile1 = Tile(id=0, name="Grass", color=(34, 139, 34), weight=1.0)
        tile2 = Tile(id=0, name="Grass", color=(34, 139, 34), weight=1.0)

        assert tile1 == tile2

    def test_tile_hashable(self):
        """Test that tiles can be used in sets/dicts."""
        tile1 = Tile(id=0, name="Grass", color=(34, 139, 34))
        tile2 = Tile(id=1, name="Water", color=(0, 105, 148))

        tile_set = {tile1, tile2}
        assert len(tile_set) == 2
        assert tile1 in tile_set
