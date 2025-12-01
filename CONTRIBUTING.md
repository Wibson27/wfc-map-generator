# Contributing to WFC Map Generator

Thank you for considering contributing to the Wave Function Collapse Map Generator! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful, professional, and constructive in all interactions.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/Wibson27/wfc-map-generator/issues)
2. If not, create a new issue with:
   - Clear, descriptive title
   - Steps to reproduce
   - Expected vs actual behavior
   - Python version, OS, and relevant environment details
   - Code samples or screenshots if applicable

### Suggesting Features

1. Check [Discussions](https://github.com/Wibson27/wfc-map-generator/discussions) for similar ideas
2. Open a new discussion or issue describing:
   - The problem your feature solves
   - Proposed solution
   - Alternative solutions considered
   - Examples of how it would be used

### Pull Requests

1. **Fork** the repository
2. **Create a branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes** following code standards:
   - Write type hints for all functions
   - Add docstrings (Google style)
   - Follow PEP 8 (enforced by Black and Ruff)
   - Write tests for new functionality

4. **Run quality checks**:
   ```bash
   # Format
   black src/ tests/

   # Lint
   ruff check src/ tests/

   # Type check
   mypy src/

   # Test
   pytest --cov
   ```

5. **Commit** using conventional commits:
   ```bash
   git commit -m "feat: add support for hexagonal grids"
   git commit -m "fix: resolve contradiction in tight spaces"
   git commit -m "docs: improve tileset creation guide"
   ```

6. **Push** to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Open a Pull Request** with:
   - Clear title describing the change
   - Description of what changed and why
   - Link to related issues
   - Screenshots/demos if applicable

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/wfc-map-generator.git
cd wfc-map-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

## Code Standards

### Style Guide

- **Formatting**: Black (line length 100)
- **Linting**: Ruff
- **Type Checking**: mypy strict mode
- **Docstrings**: Google style

### Testing

- Write tests for all new functionality
- Maintain >85% coverage
- Use descriptive test names: `test_what_when_expected`
- Follow AAA pattern (Arrange, Act, Assert)

### Documentation

- Add docstrings to all public functions/classes
- Update README.md if adding user-facing features
- Include code examples in docstrings

## Commit Message Format

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Code style (formatting, no logic change)
- `refactor`: Code refactoring
- `perf`: Performance improvement
- `test`: Adding/updating tests
- `chore`: Maintenance (dependencies, configs)

**Examples:**
```
feat(tileset): add support for weighted adjacency rules
fix(wfc): resolve infinite loop in constraint propagation
docs(readme): add performance benchmarks section
test(grid): add edge case tests for boundary conditions
```

## Review Process

1. All PRs require at least one approval
2. All CI checks must pass (tests, linting, type checking)
3. Maintainers may request changes
4. Once approved, maintainers will merge

## Project Structure

```
src/wfc_map_generator/
├── core/          # Core WFC algorithm (sensitive, test thoroughly)
├── tiles/         # Tile system (well-tested, safe to modify)
├── visualization/ # Pygame rendering (visual changes welcome)
├── utils/         # Utilities (config loaders, helpers)
└── main.py        # CLI entry point
```

## Questions?

- Open a [Discussion](https://github.com/Wibson27/wfc-map-generator/discussions)
- Ask in Pull Request comments
- Check existing documentation

Thank you for contributing! 🎉
