"""
Unit tests for Grid class.
"""

import pytest
import numpy as np
from wfc_map_generator.core.grid import Grid
from wfc_map_generator.core.wave import Wave


class TestGridCreation:
    """Test grid initialization."""

    def test_create_valid_grid(self):
        """Test creating a valid grid."""
        grid = Grid(width=10, height=10, possible_tiles={0, 1, 2})

        assert grid.width == 10
        assert grid.height == 10
        assert grid._collapsed_count == 0

    def test_create_grid_with_invalid_dimensions(self):
        """Test that invalid dimensions raise ValueError."""
        with pytest.raises(ValueError, match="must be positive"):
            Grid(width=0, height=10, possible_tiles={0})

        with pytest.raises(ValueError, match="must be positive"):
            Grid(width=10, height=-1, possible_tiles={0})

    def test_create_grid_with_no_tiles(self):
        """Test that no tiles raises ValueError."""
        with pytest.raises(ValueError, match="at least one possible tile"):
            Grid(width=10, height=10, possible_tiles=set())


class TestGridAccess:
    """Test grid access methods."""

    def test_get_wave_valid_position(self):
        """Test getting wave at valid position."""
        grid = Grid(width=5, height=5, possible_tiles={0, 1})
        wave = grid.get_wave(2, 3)

        assert isinstance(wave, Wave)
        assert not wave.collapsed

    def test_get_wave_invalid_position(self):
        """Test that invalid position raises IndexError."""
        grid = Grid(width=5, height=5, possible_tiles={0, 1})

        with pytest.raises(IndexError):
            grid.get_wave(10, 10)

        with pytest.raises(IndexError):
            grid.get_wave(-1, 0)

    def test_is_valid_position(self):
        """Test position validation."""
        grid = Grid(width=5, height=5, possible_tiles={0})

        assert grid.is_valid_position(0, 0) is True
        assert grid.is_valid_position(4, 4) is True
        assert grid.is_valid_position(5, 5) is False
        assert grid.is_valid_position(-1, 0) is False


class TestGridNeighbors:
    """Test neighbor retrieval."""

    def test_get_neighbors_center(self):
        """Test getting neighbors from center of grid."""
        grid = Grid(width=5, height=5, possible_tiles={0})
        neighbors = grid.get_neighbors(2, 2)

        assert len(neighbors) == 4
        assert (2, 1) in neighbors  # North
        assert (3, 2) in neighbors  # East
        assert (2, 3) in neighbors  # South
        assert (1, 2) in neighbors  # West

    def test_get_neighbors_corner(self):
        """Test getting neighbors from corner."""
        grid = Grid(width=5, height=5, possible_tiles={0})
        neighbors = grid.get_neighbors(0, 0)

        assert len(neighbors) == 2
        assert (1, 0) in neighbors  # East
        assert (0, 1) in neighbors  # South

    def test_get_neighbors_edge(self):
        """Test getting neighbors from edge."""
        grid = Grid(width=5, height=5, possible_tiles={0})
        neighbors = grid.get_neighbors(2, 0)

        assert len(neighbors) == 3
        assert (3, 0) in neighbors  # East
        assert (2, 1) in neighbors  # South
        assert (1, 0) in neighbors  # West


class TestGridCollapse:
    """Test grid collapse operations."""

    def test_collapse_cell(self):
        """Test collapsing a single cell."""
        grid = Grid(width=5, height=5, possible_tiles={0, 1, 2})
        weights = {0: 1.0, 1: 1.0, 2: 1.0}

        tile_id = grid.collapse_cell(2, 2, weights)

        assert tile_id in {0, 1, 2}
        assert grid.get_wave(2, 2).collapsed
        assert grid._collapsed_count == 1

    def test_collapse_already_collapsed_raises_error(self):
        """Test that collapsing already collapsed cell raises error."""
        grid = Grid(width=5, height=5, possible_tiles={0, 1})
        weights = {0: 1.0, 1: 1.0}

        grid.collapse_cell(2, 2, weights)

        with pytest.raises(ValueError, match="already collapsed"):
            grid.collapse_cell(2, 2, weights)


class TestGridLowestEntropy:
    """Test finding lowest entropy cell."""

    def test_get_lowest_entropy_all_uncollapsed(self):
        """Test finding lowest entropy when all have same entropy."""
        grid = Grid(width=5, height=5, possible_tiles={0, 1, 2})

        cell = grid.get_lowest_entropy_cell()

        assert cell is not None
        x, y = cell
        assert grid.is_valid_position(x, y)

    def test_get_lowest_entropy_with_constrained_cell(self):
        """Test finding cell with reduced entropy."""
        grid = Grid(width=3, height=3, possible_tiles={0, 1, 2})

        # Manually constrain center cell
        grid.get_wave(1, 1).constrain({0})

        cell = grid.get_lowest_entropy_cell()

        # Should return the constrained cell (entropy = 1)
        assert cell == (1, 1)

    def test_get_lowest_entropy_all_collapsed(self):
        """Test that returns None when all collapsed."""
        grid = Grid(width=2, height=2, possible_tiles={0})
        weights = {0: 1.0}

        # Collapse all cells
        for y in range(2):
            for x in range(2):
                grid.collapse_cell(x, y, weights)

        cell = grid.get_lowest_entropy_cell()

        assert cell is None


class TestGridState:
    """Test grid state queries."""

    def test_is_fully_collapsed_empty_grid(self):
        """Test that new grid is not fully collapsed."""
        grid = Grid(width=5, height=5, possible_tiles={0})

        assert grid.is_fully_collapsed() is False

    def test_is_fully_collapsed_complete_grid(self):
        """Test that fully collapsed grid returns True."""
        grid = Grid(width=2, height=2, possible_tiles={0})
        weights = {0: 1.0}

        for y in range(2):
            for x in range(2):
                grid.collapse_cell(x, y, weights)

        assert grid.is_fully_collapsed() is True

    def test_get_progress(self):
        """Test progress calculation."""
        grid = Grid(width=4, height=4, possible_tiles={0})
        weights = {0: 1.0}

        assert grid.get_progress() == 0.0

        # Collapse half the cells
        for i in range(8):
            x = i % 4
            y = i // 4
            grid.collapse_cell(x, y, weights)

        assert grid.get_progress() == 0.5


class TestGridArray:
    """Test grid array conversion."""

    def test_to_array_empty_grid(self):
        """Test array conversion for empty grid."""
        grid = Grid(width=3, height=3, possible_tiles={0, 1})
        array = grid.to_array()

        assert isinstance(array, np.ndarray)
        assert array.shape == (3, 3)
        assert np.all(array == -1)

    def test_to_array_partial_grid(self):
        """Test array conversion for partially collapsed grid."""
        grid = Grid(width=3, height=3, possible_tiles={0})
        weights = {0: 1.0}

        grid.collapse_cell(1, 1, weights)
        array = grid.to_array()

        assert array[1, 1] == 0
        assert array[0, 0] == -1


class TestGridRepresentation:
    """Test grid string representation."""

    def test_repr(self):
        """Test __repr__ method."""
        grid = Grid(width=10, height=15, possible_tiles={0, 1})
        repr_str = repr(grid)

        assert "Grid" in repr_str
        assert "10x15" in repr_str
        assert "collapsed=" in repr_str
