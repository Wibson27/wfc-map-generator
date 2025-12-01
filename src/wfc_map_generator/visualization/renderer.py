"""
Pygame-based renderer for visualizing Wave Function Collapse generation.
"""

from typing import Optional, Tuple
import pygame
import numpy as np

from wfc_map_generator.core.grid import Grid
from wfc_map_generator.tiles.tileset import TileSet
from wfc_map_generator.visualization.colors import UI_COLORS, darken_color


class Renderer:
    """
    Real-time Pygame renderer for WFC algorithm visualization.

    Displays the grid as it collapses, showing the "magic" of WFC as
    chaos snaps into perfectly logical terrain.

    Examples:
        >>> renderer = Renderer(tileset, width=800, height=600, tile_size=32)
        >>> renderer.initialize()
        >>> renderer.render(grid)
        >>> renderer.show_completion_screen()
    """

    def __init__(
        self,
        tileset: TileSet,
        width: int = 800,
        height: int = 600,
        tile_size: int = 32,
        fps: int = 60,
        show_grid: bool = True,
    ) -> None:
        """
        Initialize the renderer.

        Args:
            tileset: TileSet with tile definitions
            width: Window width in pixels
            height: Window height in pixels
            tile_size: Size of each tile in pixels
            fps: Target frames per second
            show_grid: Whether to show grid lines
        """
        self.tileset = tileset
        self.width = width
        self.height = height
        self.tile_size = tile_size
        self.fps = fps
        self.show_grid = show_grid

        self.screen: Optional[pygame.Surface] = None
        self.clock: Optional[pygame.time.Clock] = None
        self.font: Optional[pygame.font.Font] = None

        # Tile colors indexed by ID for fast access
        self._tile_colors = {tile.id: tile.color for tile in tileset.tiles}

    def initialize(self) -> None:
        """
        Initialize Pygame and create the window.

        Must be called before rendering.

        Examples:
            >>> renderer.initialize()
        """
        pygame.init()
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Wave Function Collapse - Map Generator")
        self.clock = pygame.time.Clock()

        # Initialize font for text rendering
        self.font = pygame.font.Font(None, 24)

    def render(
        self,
        grid: Grid,
        iteration: int = 0,
        show_stats: bool = True
    ) -> None:
        """
        Render the current grid state.

        Args:
            grid: Grid to render
            iteration: Current iteration number
            show_stats: Whether to show generation statistics

        Examples:
            >>> renderer.render(grid, iteration=42)
        """
        if self.screen is None:
            raise RuntimeError("Renderer not initialized. Call initialize() first.")

        # Clear screen
        self.screen.fill(UI_COLORS["background"])

        # Render grid
        self._render_grid(grid)

        # Render stats
        if show_stats:
            self._render_stats(grid, iteration)

        # Update display
        pygame.display.flip()

        # Maintain FPS
        if self.clock:
            self.clock.tick(self.fps)

    def _render_grid(self, grid: Grid) -> None:
        """
        Render the tile grid.

        Args:
            grid: Grid to render
        """
        if self.screen is None:
            return

        grid_array = grid.to_array()

        for y in range(grid.height):
            for x in range(grid.width):
                # Calculate screen position
                screen_x = x * self.tile_size
                screen_y = y * self.tile_size

                tile_id = grid_array[y, x]

                # Determine tile color
                if tile_id == -1:
                    # Uncollapsed cell - show darker gray
                    wave = grid.get_wave(x, y)
                    # Color intensity based on entropy (lower entropy = darker)
                    max_entropy = len(self._tile_colors)
                    intensity = int(50 * (1 - wave.entropy / max_entropy))
                    color = (intensity, intensity, intensity)
                else:
                    # Collapsed cell - show tile color
                    color = self._tile_colors.get(tile_id, (255, 0, 255))

                # Draw tile
                pygame.draw.rect(
                    self.screen,
                    color,
                    (screen_x, screen_y, self.tile_size, self.tile_size)
                )

                # Draw grid lines
                if self.show_grid:
                    pygame.draw.rect(
                        self.screen,
                        UI_COLORS["border"],
                        (screen_x, screen_y, self.tile_size, self.tile_size),
                        1
                    )

    def _render_stats(self, grid: Grid, iteration: int) -> None:
        """
        Render generation statistics overlay.

        Args:
            grid: Grid being generated
            iteration: Current iteration number
        """
        if self.screen is None or self.font is None:
            return

        progress = grid.get_progress()
        stats_text = [
            f"Iteration: {iteration}",
            f"Progress: {progress*100:.1f}%",
            f"Grid: {grid.width}x{grid.height}",
        ]

        y_offset = 10
        for text in stats_text:
            text_surface = self.font.render(text, True, UI_COLORS["text"])

            # Draw text background for readability
            text_rect = text_surface.get_rect()
            text_rect.topleft = (10, y_offset)

            bg_rect = text_rect.inflate(10, 5)
            pygame.draw.rect(
                self.screen,
                darken_color(UI_COLORS["background"], 0.8),
                bg_rect
            )

            # Draw text
            self.screen.blit(text_surface, text_rect)
            y_offset += 30

    def show_completion_screen(
        self,
        grid: Grid,
        success: bool,
        iterations: int
    ) -> None:
        """
        Show completion screen with generation summary.

        Args:
            grid: Final grid state
            success: Whether generation succeeded
            iterations: Total iteration count

        Examples:
            >>> renderer.show_completion_screen(grid, success=True, iterations=150)
        """
        if self.screen is None or self.font is None:
            return

        # Render final grid
        self._render_grid(grid)

        # Create overlay
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        # Render completion message
        if success:
            title = "Generation Complete!"
            color = (0, 255, 0)
        else:
            title = "Generation Failed"
            color = (255, 0, 0)

        title_font = pygame.font.Font(None, 48)
        title_surface = title_font.render(title, True, color)
        title_rect = title_surface.get_rect(center=(self.width // 2, self.height // 2 - 50))
        self.screen.blit(title_surface, title_rect)

        # Render stats
        stats = [
            f"Iterations: {iterations}",
            f"Grid Size: {grid.width}x{grid.height}",
            f"Tileset: {self.tileset.name}",
            "",
            "Press any key to close"
        ]

        y_offset = self.height // 2
        for stat in stats:
            stat_surface = self.font.render(stat, True, UI_COLORS["text"])
            stat_rect = stat_surface.get_rect(center=(self.width // 2, y_offset))
            self.screen.blit(stat_surface, stat_rect)
            y_offset += 30

        pygame.display.flip()

        # Wait for key press
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                if event.type == pygame.KEYDOWN:
                    waiting = False

            if self.clock:
                self.clock.tick(30)

    def handle_events(self) -> bool:
        """
        Handle Pygame events.

        Returns:
            False if quit event received, True otherwise

        Examples:
            >>> while renderer.handle_events():
            ...     # Render frame
            ...     renderer.render(grid)
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

        return True

    def quit(self) -> None:
        """
        Clean up and quit Pygame.

        Examples:
            >>> renderer.quit()
        """
        pygame.quit()

    def __enter__(self) -> "Renderer":
        """Context manager entry."""
        self.initialize()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.quit()
