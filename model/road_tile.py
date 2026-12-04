"""One tile of the circuit grid"""

import pygame
from constants import TILE_SIZE


class RoadTile:
    """One square of the circuit grid: its position, its terrain name and its block (or None).
    It only stores data, the drawing is done by the view (CircuitRenderer)."""

    def __init__(self, col: int, row: int):
        """Creates a road tile without block at this column and row"""
        self.col = col
        self.row = row
        self.terrain = "road"  # replaced by the terrain letter read in the circuit file
        self.block = None  # Block object, or None if the tile has no block