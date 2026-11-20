import pygame
from constants import TILE_SIZE, TERRAIN_COLORS


class CircuitRenderer:
    """Draws the tiles of a circuit using the images of a theme"""

    def __init__(self, theme=None):
        """theme: the Theme giving the tile images or None to only use colors"""
        self.theme = theme

    def draw(self, screen, circuit):
        """Draws every tile of the circuit, with its theme image or its terrain color"""
        for row_idx, row in enumerate(circuit.grid):
            for col_idx, tile in enumerate(row):
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE

                image = None
                if self.theme is not None:
                    image = self.theme.get_tile_image(tile.terrain)

                if image is not None:
                    screen.blit(image, (x, y))
                else:
                    # fallback if the theme has no image for this terrain
                    color = TERRAIN_COLORS.get(tile.terrain, (255, 0, 255))
                    pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE))
