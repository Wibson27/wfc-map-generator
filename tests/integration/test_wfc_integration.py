"""
Integration tests for Wave Function Collapse algorithm.
"""

import pytest
from wfc_map_generator.core.wfc_algorithm import WFCAlgorithm
from wfc_map_generator.tiles.tile import Tile
from wfc_map_generator.tiles.tileset import TileSet


@pytest.fixture
def complete_tileset():
    """Create a complete, valid tileset for integration testing."""
    tileset = TileSet(name="Integration Test Tileset")

    # Create tiles
    tiles = [
        Tile(id=0, name="Grass", color=(34, 139, 34), weight=1.0),
        Tile(id=1, name="Water", color=(0, 105, 148), weight=0.5),
        Tile(id=2, name="Sand", color=(194, 178, 128), weight=0.8),
    ]

    for tile in tiles:
        tileset.add_tile(tile)

    # Add comprehensive rules
    for tile in tiles:
        tileset.rules.add_symmetric_rules(tile, tile)

    tileset.rules.add_symmetric_rules(tiles[0], tiles[2])  # Grass-Sand
    tileset.rules.add_symmetric_rules(tiles[1], tiles[2])  # Water-Sand

    return tileset


class TestWFCGeneration:
    """Test complete WFC generation process."""

    def test_generate_small_map_succeeds(self, complete_tileset):
        """Test that WFC can generate a small map successfully."""
        wfc = WFCAlgorithm(
            tileset=complete_tileset,
            width=5,
            height=5,
            seed=42,
            max_iterations=1000
        )

        success = wfc.generate()

        assert success is True
        assert wfc.is_complete
        assert not wfc.has_failed
        assert wfc.grid.is_fully_collapsed()

    def test_generate_medium_map_succeeds(self, complete_tileset):
        """Test generation of medium-sized map."""
        wfc = WFCAlgorithm(
            tileset=complete_tileset,
            width=20,
            height=20,
            seed=123,
            max_iterations=10000
        )

        success = wfc.generate()

        assert success is True
        assert wfc.iteration_count > 0
        assert wfc.get_progress() == 1.0

    def test_generate_with_callback(self, complete_tileset):
        """Test generation with step callback."""
        wfc = WFCAlgorithm(
            tileset=complete_tileset,
            width=10,
            height=10,
            seed=42
        )

        callback_count = 0

        def callback(grid, iteration):
            nonlocal callback_count
            callback_count += 1
            assert iteration > 0
            assert grid is not None

        success = wfc.generate(step_callback=callback)

        assert success is True
        assert callback_count > 0

    def test_generate_step_by_step(self, complete_tileset):
        """Test step-by-step generation."""
        wfc = WFCAlgorithm(
            tileset=complete_tileset,
            width=5,
            height=5,
            seed=42
        )

        steps = 0
        while wfc.generate_step():
            steps += 1
            if steps > 1000:
                break

        assert wfc.is_complete
        assert steps > 0
        assert wfc.grid.is_fully_collapsed()

    def test_reproducible_generation_with_seed(self, complete_tileset):
        """Test that same seed produces same result."""
        wfc1 = WFCAlgorithm(
            tileset=complete_tileset,
            width=10,
            height=10,
            seed=12345
        )

        wfc2 = WFCAlgorithm(
            tileset=complete_tileset,
            width=10,
            height=10,
            seed=12345
        )

        success1 = wfc1.generate()
        success2 = wfc2.generate()

        assert success1 and success2

        array1 = wfc1.get_grid_array()
        array2 = wfc2.get_grid_array()

        # Same seed should produce identical results
        assert (array1 == array2).all()

    def test_different_seeds_produce_different_results(self, complete_tileset):
        """Test that different seeds produce different results."""
        wfc1 = WFCAlgorithm(
            tileset=complete_tileset,
            width=10,
            height=10,
            seed=111
        )

        wfc2 = WFCAlgorithm(
            tileset=complete_tileset,
            width=10,
            height=10,
            seed=222
        )

        wfc1.generate()
        wfc2.generate()

        array1 = wfc1.get_grid_array()
        array2 = wfc2.get_grid_array()

        # Different seeds should (very likely) produce different results
        assert not (array1 == array2).all()


class TestWFCConstraints:
    """Test that WFC respects tileset constraints."""

    def test_generated_map_respects_adjacency_rules(self, complete_tileset):
        """Test that generated map follows adjacency rules."""
        wfc = WFCAlgorithm(
            tileset=complete_tileset,
            width=10,
            height=10,
            seed=42
        )

        success = wfc.generate()
        assert success

        grid = wfc.grid
        array = wfc.get_grid_array()

        # Check every cell's neighbors respect the rules
        from wfc_map_generator.tiles.rules import Direction

        for y in range(grid.height):
            for x in range(grid.width):
                tile_id = array[y, x]

                # Check each direction
                neighbors = [
                    ((x, y - 1), Direction.NORTH),
                    ((x + 1, y), Direction.EAST),
                    ((x, y + 1), Direction.SOUTH),
                    ((x - 1, y), Direction.WEST),
                ]

                for (nx, ny), direction in neighbors:
                    if grid.is_valid_position(nx, ny):
                        neighbor_id = array[ny, nx]

                        # Verify this adjacency is allowed
                        allowed = complete_tileset.rules.can_place(
                            tile_id, direction, neighbor_id
                        )
                        assert allowed, (
                            f"Invalid adjacency at ({x},{y}): "
                            f"tile {tile_id} cannot have tile {neighbor_id} to the {direction.name}"
                        )


class TestWFCEdgeCases:
    """Test edge cases and error conditions."""

    def test_single_tile_tileset(self):
        """Test generation with only one tile type."""
        tileset = TileSet(name="Single Tile")
        tile = Tile(id=0, name="Only", color=(100, 100, 100))
        tileset.add_tile(tile)
        tileset.rules.add_symmetric_rules(tile, tile)

        wfc = WFCAlgorithm(tileset, width=5, height=5, seed=42)
        success = wfc.generate()

        assert success
        array = wfc.get_grid_array()
        assert (array == 0).all()

    def test_max_iterations_exceeded(self):
        """Test that generation fails gracefully when max iterations exceeded."""
        # Create overly restrictive tileset that might cause issues
        tileset = TileSet(name="Restrictive")
        for i in range(2):
            tileset.add_tile(Tile(id=i, name=f"Tile{i}", color=(i*100, 0, 0)))
            # Only add self-adjacency, making generation difficult
            tile = tileset.get_tile(i)
            tileset.rules.add_symmetric_rules(tile, tile)

        wfc = WFCAlgorithm(tileset, width=20, height=20, max_iterations=10)

        success = wfc.generate()

        # Should fail or succeed, but not hang
        assert wfc.iteration_count <= 10

    def test_invalid_tileset_raises_error(self):
        """Test that invalid tileset raises error."""
        tileset = TileSet(name="Invalid")
        tile = Tile(id=0, name="Lonely", color=(0, 0, 0))
        tileset.add_tile(tile)
        # Don't add any rules - tile has no valid placements

        with pytest.raises(ValueError, match="Invalid tileset"):
            WFCAlgorithm(tileset, width=5, height=5)
