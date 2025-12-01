"""
Wave Function Collapse Map Generator.

An intelligent procedural map generation system using the Wave Function Collapse
algorithm. Watch chaos snap into perfectly logical terrain based on constraint rules.
"""

__version__ = "1.0.0"
__author__ = "Rifqi"

from wfc_map_generator.core.wfc_algorithm import WFCAlgorithm
from wfc_map_generator.tiles.tile import Tile
from wfc_map_generator.tiles.tileset import TileSet

__all__ = ["WFCAlgorithm", "Tile", "TileSet"]
