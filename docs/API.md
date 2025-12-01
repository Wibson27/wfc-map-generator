# API Documentation

Complete API reference for Wave Function Collapse Map Generator.

## Core Module

### `WFCAlgorithm`

Main Wave Function Collapse algorithm implementation.

```python
from wfc_map_generator import WFCAlgorithm
```

#### Constructor

```python
WFCAlgorithm(
    tileset: TileSet,
    width: int,
    height: int,
    seed: Optional[int] = None,
    max_iterations: int = 10000
)
```

**Parameters:**
- `tileset` (TileSet): TileSet containing tiles and adjacency rules
- `width` (int): Grid width in tiles
- `height` (int): Grid height in tiles
- `seed` (Optional[int]): Random seed for reproducibility
- `max_iterations` (int): Maximum iterations before giving up

**Raises:**
- `ValueError`: If tileset is invalid

#### Methods

##### `generate(step_callback=None) -> bool`

Run complete WFC generation process.

**Parameters:**
- `step_callback` (Optional[Callable[[Grid, int], None]]): Callback after each step

**Returns:**
- `bool`: True if generation succeeded, False if contradiction

**Example:**
```python
wfc = WFCAlgorithm(tileset, 25, 25, seed=42)
success = wfc.generate()
if success:
    grid_array = wfc.get_grid_array()
```

##### `generate_step() -> bool`

Perform single step of WFC algorithm.

**Returns:**
- `bool`: True if more steps needed, False if complete/failed

**Example:**
```python
while wfc.generate_step():
    render(wfc.grid)
```

##### `get_grid_array() -> np.ndarray`

Get current grid state as numpy array.

**Returns:**
- `np.ndarray`: 2D array of tile IDs (-1 for uncollapsed)

##### `get_progress() -> float`

Get generation progress percentage.

**Returns:**
- `float`: Progress from 0.0 to 1.0

#### Properties

- `is_complete` (bool): Whether generation completed successfully
- `has_failed` (bool): Whether generation failed
- `iteration_count` (int): Current iteration count
- `grid` (Grid): Internal grid object

---

## Tiles Module

### `Tile`

Represents a single tile type.

```python
from wfc_map_generator.tiles import Tile

tile = Tile(
    id=0,
    name="Grass",
    color=(34, 139, 34),
    weight=1.0
)
```

**Attributes:**
- `id` (int): Unique identifier
- `name` (str): Human-readable name
- `color` (Tuple[int, int, int]): RGB color (0-255)
- `weight` (float): Probability weight (default 1.0)

### `TileSet`

Collection of tiles with adjacency rules.

```python
from wfc_map_generator.tiles import TileSet

tileset = TileSet(name="My Tileset")
tileset.add_tile(grass_tile)
tileset.rules.add_symmetric_rules(grass_tile, water_tile)
```

#### Methods

##### `add_tile(tile: Tile) -> None`

Add tile to tileset.

**Raises:**
- `ValueError`: If tile ID already exists

##### `get_tile(tile_id: int) -> Optional[Tile]`

Get tile by ID.

##### `get_tile_by_name(name: str) -> Optional[Tile]`

Get tile by name.

##### `validate() -> List[str]`

Validate tileset for consistency.

**Returns:**
- `List[str]`: Validation errors (empty if valid)

#### Properties

- `tiles` (List[Tile]): All tiles in tileset
- `tile_count` (int): Number of tiles
- `rules` (AdjacencyRules): Adjacency rules object

### `AdjacencyRules`

Manages adjacency constraints between tiles.

```python
from wfc_map_generator.tiles import Direction

rules = tileset.rules
rules.add_rule(grass, Direction.NORTH, water)
rules.add_symmetric_rules(grass, sand)
```

#### Methods

##### `add_rule(tile: Tile, direction: Direction, allowed_neighbor: Tile) -> None`

Add single directional rule.

##### `add_bidirectional_rule(tile1: Tile, tile2: Tile, direction: Direction) -> None`

Add bidirectional rule.

##### `add_symmetric_rules(tile1: Tile, tile2: Tile) -> None`

Add symmetric rules (all directions).

##### `can_place(tile_id: int, direction: Direction, neighbor_id: int) -> bool`

Check if placement is allowed.

---

## Visualization Module

### `Renderer`

Pygame-based renderer for WFC visualization.

```python
from wfc_map_generator.visualization import Renderer

renderer = Renderer(
    tileset=tileset,
    width=800,
    height=600,
    tile_size=32,
    fps=60
)

renderer.initialize()
renderer.render(grid, iteration=0)
renderer.quit()
```

#### Methods

##### `initialize() -> None`

Initialize Pygame and create window.

##### `render(grid: Grid, iteration: int = 0, show_stats: bool = True) -> None`

Render current grid state.

##### `handle_events() -> bool`

Handle Pygame events.

**Returns:**
- `bool`: False if quit event, True otherwise

##### `quit() -> None`

Clean up and quit Pygame.

---

## Utils Module

### `ConfigLoader`

Load tilesets from JSON files.

```python
from wfc_map_generator.utils import ConfigLoader

tileset = ConfigLoader.load_from_file("tileset.json")
```

#### Methods

##### `load_from_file(filepath: str) -> TileSet`

Load tileset from JSON file.

**Raises:**
- `FileNotFoundError`: If file doesn't exist
- `ValueError`: If configuration invalid
- `json.JSONDecodeError`: If JSON malformed

##### `load_from_dict(config: Dict[str, Any]) -> TileSet`

Load tileset from dictionary.

##### `save_to_file(tileset: TileSet, filepath: str) -> None`

Save tileset to JSON file.

---

## Complete Example

```python
from wfc_map_generator import WFCAlgorithm
from wfc_map_generator.tiles import Tile, TileSet, Direction
from wfc_map_generator.visualization import Renderer

# Create tileset programmatically
tileset = TileSet(name="Example")

grass = Tile(id=0, name="Grass", color=(34, 139, 34))
water = Tile(id=1, name="Water", color=(0, 105, 148))
sand = Tile(id=2, name="Sand", color=(194, 178, 128))

for tile in [grass, water, sand]:
    tileset.add_tile(tile)

# Define rules
tileset.rules.add_symmetric_rules(grass, grass)
tileset.rules.add_symmetric_rules(water, water)
tileset.rules.add_symmetric_rules(sand, sand)
tileset.rules.add_symmetric_rules(grass, sand)
tileset.rules.add_symmetric_rules(water, sand)

# Generate with visualization
wfc = WFCAlgorithm(tileset, width=25, height=25, seed=42)
renderer = Renderer(tileset, width=800, height=600)

renderer.initialize()

def callback(grid, iteration):
    renderer.render(grid, iteration)
    if not renderer.handle_events():
        return False

success = wfc.generate(step_callback=callback)

if success:
    renderer.show_completion_screen(wfc.grid, success, wfc.iteration_count)

renderer.quit()
```

---

For more examples, see the `examples/` directory and README.md.
