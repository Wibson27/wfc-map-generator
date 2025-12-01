"""
Main entry point for Wave Function Collapse Map Generator.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from wfc_map_generator.core.wfc_algorithm import WFCAlgorithm
from wfc_map_generator.utils.config_loader import ConfigLoader
from wfc_map_generator.visualization.renderer import Renderer


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Wave Function Collapse Map Generator - Watch chaos snap into logical terrain",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate map with simple terrain tileset
  wfc-generate -t examples/tilesets/simple_terrain.json -w 30 -h 30

  # Generate with custom seed for reproducibility
  wfc-generate -t examples/tilesets/city.json --seed 12345

  # Headless generation (no visualization)
  wfc-generate -t tileset.json --headless

  # Faster visualization
  wfc-generate -t tileset.json --fps 120 --tile-size 16
        """
    )

    parser.add_argument(
        "-t", "--tileset",
        type=str,
        required=True,
        help="Path to tileset JSON configuration file"
    )

    parser.add_argument(
        "-w", "--width",
        type=int,
        default=25,
        help="Grid width in tiles (default: 25)"
    )

    parser.add_argument(
        "-h", "--height",
        type=int,
        default=25,
        dest="grid_height",
        help="Grid height in tiles (default: 25)"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility (default: random)"
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        default=10000,
        help="Maximum iterations before giving up (default: 10000)"
    )

    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run without visualization (faster)"
    )

    parser.add_argument(
        "--window-width",
        type=int,
        default=800,
        help="Window width in pixels (default: 800)"
    )

    parser.add_argument(
        "--window-height",
        type=int,
        default=600,
        help="Window height in pixels (default: 600)"
    )

    parser.add_argument(
        "--tile-size",
        type=int,
        default=32,
        help="Tile size in pixels (default: 32)"
    )

    parser.add_argument(
        "--fps",
        type=int,
        default=60,
        help="Target FPS for visualization (default: 60)"
    )

    parser.add_argument(
        "--no-grid",
        action="store_true",
        help="Hide grid lines in visualization"
    )

    return parser.parse_args()


def generate_with_visualization(
    wfc: WFCAlgorithm,
    renderer: Renderer
) -> bool:
    """
    Run WFC generation with live Pygame visualization.

    Args:
        wfc: WFC algorithm instance
        renderer: Renderer instance

    Returns:
        True if generation succeeded, False otherwise
    """
    def step_callback(grid, iteration):
        """Callback for each WFC step."""
        renderer.render(grid, iteration)
        if not renderer.handle_events():
            sys.exit(0)

    renderer.initialize()
    success = wfc.generate(step_callback=step_callback)

    # Show completion screen
    renderer.show_completion_screen(
        wfc.grid,
        success=success,
        iterations=wfc.iteration_count
    )

    renderer.quit()
    return success


def generate_headless(wfc: WFCAlgorithm) -> bool:
    """
    Run WFC generation without visualization.

    Args:
        wfc: WFC algorithm instance

    Returns:
        True if generation succeeded, False otherwise
    """
    print("Generating map...")

    def progress_callback(grid, iteration):
        """Print progress every 100 iterations."""
        if iteration % 100 == 0:
            progress = grid.get_progress()
            print(f"Iteration {iteration}: {progress*100:.1f}% complete")

    success = wfc.generate(step_callback=progress_callback)

    if success:
        print(f"✓ Generation complete in {wfc.iteration_count} iterations")
    else:
        print(f"✗ Generation failed after {wfc.iteration_count} iterations")

    return success


def main() -> int:
    """
    Main entry point.

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    args = parse_args()

    # Validate tileset file
    tileset_path = Path(args.tileset)
    if not tileset_path.exists():
        print(f"Error: Tileset file not found: {args.tileset}", file=sys.stderr)
        return 1

    try:
        # Load tileset
        print(f"Loading tileset from {args.tileset}...")
        tileset = ConfigLoader.load_from_file(str(tileset_path))
        print(f"✓ Loaded tileset '{tileset.name}' with {tileset.tile_count} tiles")

    except Exception as e:
        print(f"Error loading tileset: {e}", file=sys.stderr)
        return 1

    # Initialize WFC algorithm
    print(f"Initializing {args.width}x{args.grid_height} grid...")
    wfc = WFCAlgorithm(
        tileset=tileset,
        width=args.width,
        height=args.grid_height,
        seed=args.seed,
        max_iterations=args.max_iterations
    )

    if args.seed is not None:
        print(f"Using seed: {args.seed}")

    # Generate
    try:
        if args.headless:
            success = generate_headless(wfc)
        else:
            renderer = Renderer(
                tileset=tileset,
                width=args.window_width,
                height=args.window_height,
                tile_size=args.tile_size,
                fps=args.fps,
                show_grid=not args.no_grid
            )
            success = generate_with_visualization(wfc, renderer)

    except KeyboardInterrupt:
        print("\nGeneration interrupted by user")
        return 1
    except Exception as e:
        print(f"Error during generation: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
