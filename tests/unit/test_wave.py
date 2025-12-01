"""
Unit tests for Wave class.
"""

import pytest
import random
from wfc_map_generator.core.wave import Wave


class TestWaveCreation:
    """Test wave initialization."""

    def test_create_wave_with_multiple_tiles(self):
        """Test creating wave with multiple possible tiles."""
        wave = Wave({0, 1, 2})

        assert wave.entropy == 3
        assert not wave.collapsed
        assert wave.collapsed_tile is None
        assert wave.possible_tiles == {0, 1, 2}

    def test_create_wave_with_single_tile(self):
        """Test creating wave with single possible tile."""
        wave = Wave({5})

        assert wave.entropy == 1
        assert not wave.collapsed
        assert 5 in wave.possible_tiles

    def test_create_empty_wave_raises_error(self):
        """Test that empty wave raises ValueError."""
        with pytest.raises(ValueError, match="must have at least one possible tile"):
            Wave(set())


class TestWaveEntropy:
    """Test wave entropy calculation."""

    def test_entropy_equals_tile_count(self):
        """Test that entropy equals number of possible tiles."""
        assert Wave({0}).entropy == 1
        assert Wave({0, 1}).entropy == 2
        assert Wave({0, 1, 2, 3, 4}).entropy == 5


class TestWaveConstrain:
    """Test wave constraint propagation."""

    def test_constrain_reduces_possibilities(self):
        """Test that constraining reduces possible tiles."""
        wave = Wave({0, 1, 2, 3})

        changed = wave.constrain({1, 2, 3, 4})

        assert changed is True
        assert wave.possible_tiles == {1, 2, 3}
        assert wave.entropy == 3

    def test_constrain_with_no_change(self):
        """Test that constraining with same set doesn't change wave."""
        wave = Wave({0, 1, 2})

        changed = wave.constrain({0, 1, 2, 3, 4})

        assert changed is False
        assert wave.possible_tiles == {0, 1, 2}

    def test_constrain_to_empty_raises_error(self):
        """Test that constraining to empty set raises ValueError."""
        wave = Wave({0, 1, 2})

        with pytest.raises(ValueError, match="Contradiction"):
            wave.constrain({3, 4, 5})

    def test_constrain_collapsed_wave_no_change(self):
        """Test that constraining collapsed wave has no effect."""
        wave = Wave({0, 1, 2})
        wave.collapse({0: 1.0, 1: 1.0, 2: 1.0}, rng=random.Random(42))

        changed = wave.constrain({0, 1})

        assert changed is False
        assert wave.collapsed


class TestWaveCollapse:
    """Test wave collapse operation."""

    def test_collapse_to_single_tile(self):
        """Test that collapse selects single tile."""
        wave = Wave({0, 1, 2})
        rng = random.Random(42)

        tile_id = wave.collapse({0: 1.0, 1: 1.0, 2: 1.0}, rng=rng)

        assert wave.collapsed
        assert wave.collapsed_tile == tile_id
        assert tile_id in {0, 1, 2}
        assert wave.entropy == 1

    def test_collapse_respects_weights(self):
        """Test that collapse uses weights (probabilistic test)."""
        # With very high weight for tile 0, it should be chosen most often
        results = []
        for seed in range(100):
            wave = Wave({0, 1, 2})
            rng = random.Random(seed)
            tile_id = wave.collapse({0: 100.0, 1: 1.0, 2: 1.0}, rng=rng)
            results.append(tile_id)

        # Tile 0 should be chosen significantly more often
        count_0 = results.count(0)
        assert count_0 > 80  # Should be chosen >80% of the time

    def test_collapse_already_collapsed_raises_error(self):
        """Test that collapsing collapsed wave raises ValueError."""
        wave = Wave({0, 1})
        wave.collapse({0: 1.0, 1: 1.0}, rng=random.Random(42))

        with pytest.raises(ValueError, match="already collapsed"):
            wave.collapse({0: 1.0, 1: 1.0})

    def test_collapse_uses_default_weights(self):
        """Test that collapse works with missing weights."""
        wave = Wave({0, 1, 2})
        rng = random.Random(42)

        # Only provide weight for tile 0
        tile_id = wave.collapse({0: 1.0}, rng=rng)

        assert tile_id in {0, 1, 2}
        assert wave.collapsed


class TestWaveRepresentation:
    """Test wave string representations."""

    def test_repr_uncollapsed(self):
        """Test __repr__ for uncollapsed wave."""
        wave = Wave({0, 1, 2})
        repr_str = repr(wave)

        assert "Wave" in repr_str
        assert "entropy=3" in repr_str
        assert "possible" in repr_str

    def test_repr_collapsed(self):
        """Test __repr__ for collapsed wave."""
        wave = Wave({0, 1, 2})
        wave.collapse({0: 1.0, 1: 1.0, 2: 1.0}, rng=random.Random(42))

        repr_str = repr(wave)

        assert "Wave" in repr_str
        assert "collapsed=" in repr_str
