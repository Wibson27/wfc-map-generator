"""
Wave Function Collapse algorithm implementation.

This is the core logic that generates maps by iteratively collapsing
superposition states and propagating constraints.
"""

from typing import Optional, Set, Callable, Tuple
import random
from collections import deque

from wfc_map_generator.core.grid import Grid
from wfc_map_generator.tiles.tileset import TileSet
from wfc_map_generator.tiles.rules import Direction


class WFCAlgorithm:
    """
    Wave Function Collapse algorithm for procedural generation.

    The algorithm works in three steps repeated until complete:
    1. Observe: Pick the lowest entropy cell and collapse it to a single tile
    2. Propagate: Update neighbors to reflect new constraints
    3. Repeat: Until all cells are collapsed or contradiction occurs

    Examples:
        >>> tileset = create_simple_tileset()
        >>> wfc = WFCAlgorithm(tileset, width=20, height=20)
        >>> success = wfc.generate()
        >>> if success:
        ...     grid = wfc.get_grid_array()
    """

    def __init__(
        self,
        tileset: TileSet,
        width: int,
        height: int,
        seed: Optional[int] = None,
        max_iterations: int = 10000,
    ) -> None:
        """
        Initialize WFC algorithm with a tileset and grid dimensions.

        Args:
            tileset: TileSet containing tiles and adjacency rules
            width: Grid width in tiles
            height: Grid height in tiles
            seed: Random seed for reproducibility (None for random)
            max_iterations: Maximum iterations before giving up

        Raises:
            ValueError: If tileset is invalid or dimensions are invalid
        """
        # Validate tileset
        errors = tileset.validate()
        if errors:
            raise ValueError(f"Invalid tileset: {'; '.join(errors)}")

        self.tileset = tileset
        self.width = width
        self.height = height
        self.max_iterations = max_iterations

        # Initialize RNG
        self._rng = random.Random(seed)

        # Create tile weights dict for collapse
        self._weights = {tile.id: tile.weight for tile in tileset.tiles}

        # Initialize grid
        possible_tiles = {tile.id for tile in tileset.tiles}
        self.grid = Grid(width, height, possible_tiles)

        # Generation state
        self._iteration = 0
        self._complete = False
        self._failed = False

    def generate(
        self,
        step_callback: Optional[Callable[[Grid, int], None]] = None
    ) -> bool:
        """
        Run the complete WFC generation process.

        Args:
            step_callback: Optional callback called after each step with (grid, iteration)
                          Useful for visualization

        Returns:
            True if generation succeeded, False if contradiction occurred

        Examples:
            >>> def visualize(grid, iteration):
            ...     print(f"Step {iteration}: {grid.get_progress()*100:.1f}% complete")
            >>> success = wfc.generate(step_callback=visualize)
        """
        self._iteration = 0
        self._complete = False
        self._failed = False

        try:
            while not self.grid.is_fully_collapsed():
                if self._iteration >= self.max_iterations:
                    self._failed = True
                    return False

                # Observe: Collapse lowest entropy cell
                cell = self.grid.get_lowest_entropy_cell()
                if cell is None:
                    break

                x, y = cell
                self._collapse_cell(x, y)

                # Propagate: Update neighbors
                self._propagate(x, y)

                self._iteration += 1

                # Call visualization callback if provided
                if step_callback:
                    step_callback(self.grid, self._iteration)

            self._complete = True
            return True

        except ValueError as e:
            # Contradiction occurred
            self._failed = True
            return False

    def generate_step(self) -> bool:
        """
        Perform a single step of the WFC algorithm.

        Useful for step-by-step visualization or interactive generation.

        Returns:
            True if step succeeded and more steps needed, False if complete or failed

        Examples:
            >>> wfc = WFCAlgorithm(tileset, 20, 20)
            >>> while wfc.generate_step():
            ...     render_current_state(wfc.grid)
        """
        if self._complete or self._failed or self.grid.is_fully_collapsed():
            return False

        if self._iteration >= self.max_iterations:
            self._failed = True
            return False

        try:
            # Observe
            cell = self.grid.get_lowest_entropy_cell()
            if cell is None:
                self._complete = True
                return False

            x, y = cell
            self._collapse_cell(x, y)

            # Propagate
            self._propagate(x, y)

            self._iteration += 1

            return not self.grid.is_fully_collapsed()

        except ValueError:
            self._failed = True
            return False

    def _collapse_cell(self, x: int, y: int) -> None:
        """
        Collapse a specific cell to a single tile.

        Args:
            x: X coordinate
            y: Y coordinate
        """
        self.grid.collapse_cell(x, y, self._weights)

    def _propagate(self, start_x: int, start_y: int) -> None:
        """
        Propagate constraints from a collapsed cell to neighbors.

        Uses breadth-first search to propagate changes through the grid.
        This is the key to WFC - each collapse constrains neighbors,
        which constrains their neighbors, etc.

        Args:
            start_x: X coordinate of recently collapsed cell
            start_y: Y coordinate of recently collapsed cell
        """
        # Queue of cells to propagate from
        queue: deque[Tuple[int, int]] = deque([(start_x, start_y)])
        visited: Set[Tuple[int, int]] = set()

        while queue:
            x, y = queue.popleft()

            if (x, y) in visited:
                continue
            visited.add((x, y))

            current_wave = self.grid.get_wave(x, y)

            # For each direction, constrain neighbors
            directions = [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]
            neighbor_positions = self.grid.get_neighbors(x, y)

            for direction, (nx, ny) in zip(directions, neighbor_positions):
                neighbor_wave = self.grid.get_wave(nx, ny)

                if neighbor_wave.collapsed:
                    continue

                # Calculate allowed tiles for neighbor based on current cell
                allowed_tiles: Set[int] = set()

                for current_tile_id in current_wave.possible_tiles:
                    allowed_from_current = self.tileset.rules.get_allowed_neighbors(
                        current_tile_id, direction
                    )
                    allowed_tiles.update(allowed_from_current)

                # Constrain neighbor
                if allowed_tiles:
                    changed = neighbor_wave.constrain(allowed_tiles)

                    # If neighbor changed, add to queue for further propagation
                    if changed and (nx, ny) not in visited:
                        queue.append((nx, ny))

    def get_grid_array(self):
        """
        Get the current grid state as a numpy array.

        Returns:
            2D numpy array of tile IDs (-1 for uncollapsed cells)

        Examples:
            >>> array = wfc.get_grid_array()
            >>> print(array)
        """
        return self.grid.to_array()

    def get_progress(self) -> float:
        """
        Get generation progress as a percentage.

        Returns:
            Progress from 0.0 to 1.0
        """
        return self.grid.get_progress()

    @property
    def is_complete(self) -> bool:
        """Check if generation completed successfully."""
        return self._complete

    @property
    def has_failed(self) -> bool:
        """Check if generation failed due to contradiction."""
        return self._failed

    @property
    def iteration_count(self) -> int:
        """Get current iteration count."""
        return self._iteration

    def __repr__(self) -> str:
        """Return string representation for debugging."""
        status = "complete" if self._complete else "failed" if self._failed else "in progress"
        return (
            f"WFCAlgorithm({self.width}x{self.height}, "
            f"iteration={self._iteration}, status={status})"
        )
