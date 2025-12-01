# Wave Function Collapse Map Generator

[![CI](https://github.com/Wibson27/wfc-map-generator/workflows/CI/badge.svg)](https://github.com/Wibson27/wfc-map-generator/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Intelligent procedural map generation using Wave Function Collapse algorithm. Watch chaos snap into perfectly logical terrain.**

![WFC Generation Demo](docs/images/demo.gif)
*Real-time visualization of Wave Function Collapse algorithm creating coherent terrain*

## 🌟 Overview

Most procedural generation is just random noise. **Wave Function Collapse (WFC)** is different—it's an algorithm inspired by quantum mechanics that creates perfectly constrained, coherent maps. Think of it like solving a Sudoku puzzle, but for terrain generation.

### The Magic

1. **Define Rules**: Set strict constraints (e.g., "Water cannot touch Road," "Grass connects to Forest")
2. **Quantum Superposition**: Every tile starts as a superposition of all possibilities
3. **Intelligent Collapse**: The algorithm picks the most constrained cell, collapses it to a single tile, and propagates consequences
4. **Coherent Result**: Watch chaos transform into a perfectly logical city, dungeon, or terrain

### Why It's Special

- 🧠 **Constraint-Based Intelligence**: Not random—purely logical based on your rules
- 🎯 **Guaranteed Coherence**: Every tile placement respects adjacency constraints
- 🔄 **Propagation Magic**: Each collapse cascades through neighbors, creating emergent patterns
- 🎨 **Infinite Variety**: Same rules, different seeds = endless unique maps

---

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/Wibson27/wfc-map-generator.git
cd wfc-map-generator

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install package in development mode
pip install -e .
```

### Generate Your First Map

```bash
# Generate a simple terrain map (30x30 grid)
wfc-generate -t examples/tilesets/simple_terrain.json -w 30 -h 30

# Generate a city layout
wfc-generate -t examples/tilesets/city.json -w 25 -h 25

# Generate a dungeon with custom seed (reproducible)
wfc-generate -t examples/tilesets/dungeon.json --seed 12345
```

### Watch the Magic Happen

The visualization shows the algorithm in action:
- **Dark cells**: High entropy (many possibilities)
- **Bright cells**: Collapsed to specific tiles
- Watch the wave function "collapse" from chaos to order

---

## 📋 Features

### Core Capabilities

✅ **Full WFC Algorithm Implementation**
- Entropy-based cell selection (always collapse most constrained first)
- Bidirectional constraint propagation
- Weighted random tile selection
- Contradiction detection and handling

✅ **Real-Time Pygame Visualization**
- Watch the algorithm work step-by-step
- Visual entropy gradient
- Generation statistics overlay
- Completion screen with metrics

✅ **Flexible Tileset System**
- JSON-based tileset definitions
- RGB color customization
- Weighted tile probabilities
- Directional and symmetric adjacency rules

✅ **Production-Ready Code**
- Type hints throughout (mypy strict mode)
- Comprehensive test suite (>85% coverage)
- Full documentation (docstrings everywhere)
- CI/CD pipeline with GitHub Actions

---

## 🏗️ Architecture

### Project Structure

```
wfc-map-generator/
├── src/wfc_map_generator/
│   ├── core/              # Core WFC algorithm
│   │   ├── wfc_algorithm.py   # Main WFC implementation
│   │   ├── grid.py            # 2D grid management
│   │   └── wave.py            # Wave function (superposition state)
│   ├── tiles/             # Tile system
│   │   ├── tile.py            # Tile data class
│   │   ├── tileset.py         # Tileset management
│   │   └── rules.py           # Adjacency constraint rules
│   ├── visualization/     # Pygame rendering
│   │   ├── renderer.py        # Real-time visualization
│   │   └── colors.py          # Color utilities
│   ├── utils/             # Utilities
│   │   └── config_loader.py   # JSON tileset loader
│   └── main.py            # CLI entry point
├── tests/
│   ├── unit/              # Unit tests (70% of tests)
│   ├── integration/       # Integration tests (30%)
│   └── conftest.py        # Pytest fixtures
├── examples/
│   └── tilesets/          # Example tileset configurations
├── docs/                  # Documentation
├── .github/workflows/     # CI/CD pipeline
└── pyproject.toml         # Project configuration
```

### Algorithm Flow

```
1. Initialize Grid
   ↓
   [Every cell is superposition of all possible tiles]

2. Loop Until Complete:
   ↓
   a) Observe (Collapse)
      - Find cell with lowest entropy
      - Collapse to single tile (weighted random)
   ↓
   b) Propagate (Constrain)
      - Update neighbors based on adjacency rules
      - Eliminate impossible options
      - Propagate changes through grid (BFS)
   ↓
   c) Repeat

3. Result: Fully Collapsed Grid
   ↓
   [Coherent map respecting all constraints]
```

---

## 🎯 Usage

### Command-Line Interface

```bash
# Basic usage
wfc-generate -t <tileset.json> -w <width> -h <height>

# Options
wfc-generate \
  -t examples/tilesets/simple_terrain.json \  # Tileset file
  -w 30 \                                      # Grid width
  -h 30 \                                      # Grid height
  --seed 42 \                                  # Random seed (reproducible)
  --max-iterations 10000 \                     # Max iterations
  --tile-size 32 \                             # Tile size in pixels
  --fps 60 \                                   # Target FPS
  --headless                                   # No visualization (faster)

# Headless generation (for server/batch processing)
wfc-generate -t tileset.json --headless
```

### Python API

```python
from wfc_map_generator import WFCAlgorithm
from wfc_map_generator.utils import ConfigLoader

# Load tileset from JSON
tileset = ConfigLoader.load_from_file("examples/tilesets/simple_terrain.json")

# Create WFC instance
wfc = WFCAlgorithm(
    tileset=tileset,
    width=25,
    height=25,
    seed=12345,  # Optional: for reproducibility
    max_iterations=10000
)

# Generate map
success = wfc.generate()

if success:
    # Get result as numpy array
    grid_array = wfc.get_grid_array()
    print(f"Generation complete in {wfc.iteration_count} iterations")
else:
    print("Generation failed (contradiction)")
```

### Custom Tileset Creation

Create a JSON file defining tiles and adjacency rules:

```json
{
  "name": "My Custom Tileset",
  "tiles": [
    {
      "id": 0,
      "name": "Grass",
      "color": [34, 139, 34],
      "weight": 1.0
    },
    {
      "id": 1,
      "name": "Water",
      "color": [0, 105, 148],
      "weight": 0.5
    }
  ],
  "rules": [
    {
      "tile1": "Grass",
      "tile2": "Grass",
      "type": "symmetric"
    },
    {
      "tile1": "Grass",
      "tile2": "Water",
      "type": "directional",
      "direction": "north"
    }
  ]
}
```

**Rule Types:**
- `symmetric`: Tiles can be adjacent in all directions
- `directional`: Specific directional constraint (north/east/south/west)

---

## 🧪 Testing

Comprehensive test suite with unit and integration tests:

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src/wfc_map_generator --cov-report=html

# Run specific test file
pytest tests/unit/test_wfc_algorithm.py

# Run with verbose output
pytest -v

# Open coverage report
open htmlcov/index.html
```

**Test Coverage:**
- Unit tests: Core components (Tile, Wave, Grid, WFC)
- Integration tests: Complete generation workflows
- Edge cases: Single-tile maps, contradictions, max iterations
- Target coverage: >85%

---

## 🔧 Development

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/Wibson27/wfc-map-generator.git
cd wfc-map-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install development dependencies
pip install -r requirements.txt

# Install pre-commit hooks (recommended)
pip install pre-commit
pre-commit install
```

### Code Quality Tools

```bash
# Format code with Black
black src/ tests/

# Lint with Ruff
ruff check src/ tests/

# Type check with mypy
mypy src/

# Run all quality checks
black src/ tests/ && ruff check src/ tests/ && mypy src/ && pytest
```

### Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make changes following code style guidelines
4. Write tests for new functionality
5. Ensure all tests pass (`pytest`)
6. Commit with conventional commits (`feat: add amazing feature`)
7. Push to branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

**Commit Convention:**
```
feat: Add new feature
fix: Fix bug
docs: Update documentation
style: Format code
refactor: Refactor code
test: Add tests
chore: Update dependencies
```

---

## 📚 Documentation

### Algorithm Resources

- [Original WFC Paper](https://github.com/mxgmn/WaveFunctionCollapse) by Maxim Gumin
- [Quantum Mechanics Analogy](https://en.wikipedia.org/wiki/Wave_function_collapse)
- [Constraint Satisfaction Problems](https://en.wikipedia.org/wiki/Constraint_satisfaction_problem)

### API Documentation

Full API documentation available in docstrings:

```python
# Example: View WFCAlgorithm documentation
from wfc_map_generator import WFCAlgorithm
help(WFCAlgorithm)

# View Tile documentation
from wfc_map_generator.tiles import Tile
help(Tile)
```

---

## 🎨 Examples

### Example Tilesets

The repository includes three pre-configured tilesets:

1. **Simple Terrain** (`simple_terrain.json`)
   - Tiles: Grass, Water, Sand, Forest
   - Use case: Natural landscapes
   - Complexity: Beginner

2. **City** (`city.json`)
   - Tiles: Road, Building, Park, Water, Sidewalk
   - Use case: Urban layouts
   - Complexity: Intermediate

3. **Dungeon** (`dungeon.json`)
   - Tiles: Floor, Wall, Door, Corridor
   - Use case: Procedural dungeons
   - Complexity: Intermediate

### Use Cases

- 🎮 **Game Development**: Procedural level generation
- 🗺️ **Map Generation**: Terrain, cities, dungeons
- 🧩 **Puzzle Games**: Constraint-based layouts
- 🎨 **Generative Art**: Coherent pattern creation
- 📊 **Data Visualization**: Spatial constraint satisfaction

---

## ⚡ Performance

### Optimization Tips

1. **Grid Size**: 50x50 typically completes in <5 seconds
2. **Headless Mode**: Use `--headless` for 10x faster generation
3. **Rule Complexity**: Simpler rules = faster collapse
4. **Tile Count**: More tiles = more entropy = slower

### Benchmarks

| Grid Size | Tiles | Avg Time | Iterations |
|-----------|-------|----------|------------|
| 10x10     | 3     | <0.1s    | ~50        |
| 25x25     | 4     | ~0.5s    | ~300       |
| 50x50     | 5     | ~3s      | ~1200      |
| 100x100   | 5     | ~15s     | ~5000      |

*Tested on Intel i7, Python 3.11, headless mode*

---

## 🐛 Troubleshooting

### Common Issues

**Generation Fails (Contradiction)**
- Cause: Rules too strict, no valid placements remain
- Fix: Relax adjacency constraints, add more tile-to-tile rules

**Very Slow Generation**
- Cause: High entropy (many tiles, complex rules)
- Fix: Reduce grid size, simplify tileset, use `--headless`

**Pygame Window Not Responding**
- Cause: Generation step callback blocking
- Fix: Reduce `--fps` or use `--headless`

**Import Errors**
- Cause: Package not installed or wrong Python version
- Fix: `pip install -e .` and ensure Python 3.10+

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2025 Rifqi

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

## 🙏 Acknowledgments

- **Maxim Gumin** - Original Wave Function Collapse algorithm
- **Quantum Mechanics** - Inspiration for the algorithm's elegant approach
- **Python Community** - Excellent libraries (NumPy, Pygame, Pytest)

---

## 🔗 Links

- **Repository**: [github.com/Wibson27/wfc-map-generator](https://github.com/Wibson27/wfc-map-generator)
- **Issues**: [Report bugs or request features](https://github.com/Wibson27/wfc-map-generator/issues)
- **Discussions**: [Ask questions and share creations](https://github.com/Wibson27/wfc-map-generator/discussions)

---

## 📈 Project Status

- ✅ **v1.0.0**: Core WFC algorithm, visualization, CLI
- 🚧 **v1.1.0** (Planned): Additional tileset examples, performance optimizations
- 🚧 **v2.0.0** (Future): 3D support, multi-threaded generation

---

**Made with ❤️ using Python, NumPy, and Pygame**

*Watch chaos snap into perfect order. That's the magic of Wave Function Collapse.*
