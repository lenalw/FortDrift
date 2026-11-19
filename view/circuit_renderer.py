import pygame
from constants import TILE_SIZE, TERRAIN_COLORS

class CircuitRenderer:
    """ """
    def __init__(self, assets):
        self.assets = assets

    def draw(self, screen, circuit):
        """Draw every tile of the circuit with a color depending on its terrain"""

        for row_idx, row in enumerate(circuit.grid):
            for col_idx, tile in enumerate(row):
                color = TERRAIN_COLORS.get(tile.terrain, (255, 0, 255))
                pygame.draw.rect(screen, color, (col_idx * TILE_SIZE, row_idx * TILE_SIZE, TILE_SIZE, TILE_SIZE))
