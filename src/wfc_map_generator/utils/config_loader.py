"""
Configuration loader for loading tilesets from JSON files.
"""

import json
from pathlib import Path
from typing import Dict, Any

from wfc_map_generator.tiles.tile import Tile
from wfc_map_generator.tiles.tileset import TileSet
from wfc_map_generator.tiles.rules import Direction


class ConfigLoader:
    """
    Load tilesets from JSON configuration files.

    Expected JSON format:
    {
        "name": "Tileset Name",
        "tiles": [
            {
                "id": 0,
                "name": "Grass",
                "color": [34, 139, 34],
                "weight": 1.0
            }
        ],
        "rules": [
            {
                "tile1": "Grass",
                "tile2": "Water",
                "type": "symmetric"  // or "directional"
                // For directional: "direction": "north"
            }
        ]
    }

    Examples:
        >>> loader = ConfigLoader()
        >>> tileset = loader.load_from_file("examples/tilesets/simple.json")
    """

    @staticmethod
    def load_from_file(filepath: str) -> TileSet:
        """
        Load a tileset from a JSON file.

        Args:
            filepath: Path to the JSON configuration file

        Returns:
            Loaded TileSet

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If configuration is invalid
            json.JSONDecodeError: If JSON is malformed

        Examples:
            >>> tileset = ConfigLoader.load_from_file("tileset.json")
        """
        path = Path(filepath)

        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {filepath}")

        with open(path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        return ConfigLoader.load_from_dict(config)

    @staticmethod
    def load_from_dict(config: Dict[str, Any]) -> TileSet:
        """
        Load a tileset from a configuration dictionary.

        Args:
            config: Configuration dictionary

        Returns:
            Loaded TileSet

        Raises:
            ValueError: If configuration is invalid
        """
        # Validate required fields
        if "tiles" not in config:
            raise ValueError("Configuration must have 'tiles' field")

        # Create tileset
        name = config.get("name", "Unnamed TileSet")
        tileset = TileSet(name=name)

        # Load tiles
        tiles_by_name: Dict[str, Tile] = {}

        for tile_data in config["tiles"]:
            tile = ConfigLoader._load_tile(tile_data)
            tileset.add_tile(tile)
            tiles_by_name[tile.name] = tile

        # Load rules
        if "rules" in config:
            for rule_data in config["rules"]:
                ConfigLoader._load_rule(rule_data, tiles_by_name, tileset)

        # Validate
        errors = tileset.validate()
        if errors:
            raise ValueError(f"Invalid tileset configuration: {'; '.join(errors)}")

        return tileset

    @staticmethod
    def _load_tile(data: Dict[str, Any]) -> Tile:
        """
        Load a single tile from configuration data.

        Args:
            data: Tile configuration dictionary

        Returns:
            Loaded Tile

        Raises:
            ValueError: If tile data is invalid
        """
        required_fields = ["id", "name", "color"]
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Tile configuration missing required field: {field}")

        tile_id = data["id"]
        name = data["name"]
        color = tuple(data["color"])
        weight = data.get("weight", 1.0)

        if len(color) != 3:
            raise ValueError(f"Tile '{name}' color must be RGB tuple, got {color}")

        return Tile(id=tile_id, name=name, color=color, weight=weight)

    @staticmethod
    def _load_rule(
        data: Dict[str, Any],
        tiles: Dict[str, Tile],
        tileset: TileSet
    ) -> None:
        """
        Load a single adjacency rule.

        Args:
            data: Rule configuration dictionary
            tiles: Dictionary mapping tile names to Tile objects
            tileset: TileSet to add rules to

        Raises:
            ValueError: If rule data is invalid
        """
        required_fields = ["tile1", "tile2", "type"]
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Rule configuration missing required field: {field}")

        tile1_name = data["tile1"]
        tile2_name = data["tile2"]
        rule_type = data["type"]

        if tile1_name not in tiles:
            raise ValueError(f"Rule references unknown tile: {tile1_name}")
        if tile2_name not in tiles:
            raise ValueError(f"Rule references unknown tile: {tile2_name}")

        tile1 = tiles[tile1_name]
        tile2 = tiles[tile2_name]

        if rule_type == "symmetric":
            # Tiles can be adjacent in all directions
            tileset.rules.add_symmetric_rules(tile1, tile2)

        elif rule_type == "directional":
            # Specific directional rule
            if "direction" not in data:
                raise ValueError("Directional rule must specify 'direction'")

            direction_str = data["direction"].upper()
            try:
                direction = Direction[direction_str]
            except KeyError:
                raise ValueError(
                    f"Invalid direction: {direction_str}. "
                    f"Must be one of: {', '.join(d.name for d in Direction)}"
                )

            tileset.rules.add_bidirectional_rule(tile1, tile2, direction)

        else:
            raise ValueError(
                f"Invalid rule type: {rule_type}. Must be 'symmetric' or 'directional'"
            )

    @staticmethod
    def save_to_file(tileset: TileSet, filepath: str) -> None:
        """
        Save a tileset to a JSON file.

        Args:
            tileset: TileSet to save
            filepath: Path to save the configuration file

        Examples:
            >>> ConfigLoader.save_to_file(tileset, "output.json")
        """
        config = {
            "name": tileset.name,
            "tiles": [
                {
                    "id": tile.id,
                    "name": tile.name,
                    "color": list(tile.color),
                    "weight": tile.weight,
                }
                for tile in tileset.tiles
            ],
            "rules": []
        }

        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
