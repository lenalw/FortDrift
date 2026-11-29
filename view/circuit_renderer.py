import pygame
from constants import (
    TILE_SIZE, TERRAIN_TYPES, LETTER_TO_BLOCK, BLOCK_COLORS, FINISH_SQUARES
)
from model.circuit import Circuit
from view.asset_manager import AssetManager
from view.theme import Theme


class CircuitRenderer:
    """Draws the tiles of a circuit using the images of a theme"""

    def __init__(self, assets: AssetManager, theme: Theme | None = None) -> None:
        """assets: the AssetManager, theme: the Theme giving the tile images or None to only use colors"""
        self.theme = theme

        #block images loaded once here so we dont rescale them every frame
        self.block_images = dict()
        for block in LETTER_TO_BLOCK.values():
            image = assets.get(f"blocks/{block}")
            if image is not None:
                self.block_images[block] = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))

        #SRCALPHA so the checkpoint can be see-through
        self.checkpoint_overlay = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        self.checkpoint_overlay.fill(BLOCK_COLORS["checkpoint"])

    def draw(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Draws every tile of the circuit, with its theme image or its terrain color, and its block if there is one"""
        for row_idx, row in enumerate(circuit.grid):
            for col_idx, tile in enumerate(row):
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE

                self.draw_terrain(screen, tile.terrain, x, y)
                if tile.block is not None:
                    self._draw_block(screen, tile.block.get_name(), x, y)

    def draw_terrain(self, screen: pygame.Surface, terrain: str, x: int, y: int) -> None:
        """Draws one terrain tile with the theme image or the terrain color"""
        image = None
        if self.theme is not None:
            image = self.theme.get_tile_image(terrain)

        if image is not None:
            screen.blit(image, (x, y))
        else:
            # fallback if the theme has no image for this terrain
            color = TERRAIN_TYPES.get(terrain, (255, 0, 255))
            pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE))

    def _draw_block(self, screen: pygame.Surface, block: str, x: int, y: int) -> None:
        """Draws one block with its image, or a simple shape if there is no image yet"""
        image = self.block_images.get(block)
        if image is not None:
            screen.blit(image, (x, y))
        elif block == "finish":
            self._draw_checkerboard(screen, x, y)
        elif block == "boost":
            #smaller than the tile so we still see the road around
            margin = TILE_SIZE // 4
            rect = (x + margin, y + margin, TILE_SIZE - 2 * margin, TILE_SIZE - 2 * margin)
            pygame.draw.rect(screen, BLOCK_COLORS["boost"], rect, border_radius=6)
        elif block == "checkpoint":
            screen.blit(self.checkpoint_overlay, (x, y))
        elif block.startswith("start"):
            #last param = border width so only the outline is drawn
            pygame.draw.rect(screen, BLOCK_COLORS["start"], (x, y, TILE_SIZE, TILE_SIZE), 3)

    def _draw_checkerboard(self, screen: pygame.Surface, x: int, y: int) -> None:
        """Draws the finish line as a black and white checkerboard"""
        size = TILE_SIZE // FINISH_SQUARES
        for i in range(FINISH_SQUARES):
            for j in range(FINISH_SQUARES):
                #i + j even -> light, odd -> dark
                if (i + j) % 2 == 0:
                    color = BLOCK_COLORS["finish_light"]
                else:
                    color = BLOCK_COLORS["finish_dark"]
                pygame.draw.rect(screen, color, (x + i * size, y + j * size, size, size))
