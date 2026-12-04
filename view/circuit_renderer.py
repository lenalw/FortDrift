"""Draws the circuit: ground tiles, decor and blocks"""

import pygame
from constants import (
    TILE_SIZE, TERRAIN_TYPES, LETTER_TO_BLOCK, BLOCK_COLORS, FINISH_SQUARES,
    DASH_LENGTH, CHECKPOINT_LINE_WIDTH, CHECKPOINT_FLAG_SIZE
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

        #same grey flag as in the HUD, it does not wave here because the circuit is drawn only once
        self.checkpoint_flag = None
        flag = assets.get("items/flag_gray_1")
        if flag is not None:
            self.checkpoint_flag = pygame.transform.scale(flag, (CHECKPOINT_FLAG_SIZE, CHECKPOINT_FLAG_SIZE))

        #the circuit does not change during a race: it is drawn once on this surface, then only pasted each frame
        #(and the random tile images stay the same instead of changing every frame)
        self.background = None
        self.background_circuit = None #circuit and theme used to draw self.background
        self.background_theme = None

    def draw(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Draws the circuit, the background is drawn again only if the circuit or the theme changed"""
        if circuit is not self.background_circuit or self.theme is not self.background_theme:
            self._build_background(circuit)
        screen.blit(self.background, (0, 0))

    def _build_background(self, circuit: Circuit) -> None:
        """Draws every tile of the circuit (theme image or terrain color), the theme decor and the blocks on self.background"""
        self.background = pygame.Surface((circuit.pixel_width(), circuit.pixel_height()))
        for row_idx, row in enumerate(circuit.grid):
            for col_idx, tile in enumerate(row):
                self.draw_terrain(self.background, tile.terrain, col_idx * TILE_SIZE, row_idx * TILE_SIZE, True)

        # decor after the tiles (ex: buildings over several tiles) and before the blocks so it never hides them
        if self.theme is not None:
            self.theme.draw_decor(self.background, circuit)

        for row_idx, row in enumerate(circuit.grid):
            for col_idx, tile in enumerate(row):
                if tile.block is None:
                    continue
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE
                if tile.block.get_name() == "checkpoint":
                    #a checkpoint next to another one on the left or right -> the band is horizontal
                    left = self._is_checkpoint(circuit, col_idx - 1, row_idx)
                    right = self._is_checkpoint(circuit, col_idx + 1, row_idx)

                    if left or right:
                        #a flag only at the ends of the band, so 2 flags per checkpoint
                        self._draw_block(self.background, "checkpoint", x, y, True, not left, not right)

                    else:
                        up = self._is_checkpoint(circuit, col_idx, row_idx - 1)
                        down = self._is_checkpoint(circuit, col_idx, row_idx + 1)
                        self._draw_block(self.background, "checkpoint", x, y, False, not up, not down)

                else:
                    self._draw_block(self.background, tile.block.get_name(), x, y)

        self.background_circuit = circuit
        self.background_theme = self.theme

    def draw_terrain(self, screen: pygame.Surface, terrain: str, x: int, y: int, random_image: bool = False) -> None:
        """Draws one terrain tile with the theme image or the terrain color
        random_image: True to use one of the theme's images for this terrain, False for its main image (menu)"""
        image = None
        if self.theme is not None:
            if random_image:
                image = self.theme.get_random_tile_image(terrain)
            else:
                image = self.theme.get_tile_image(terrain)

        if image is not None:
            screen.blit(image, (x, y))
        else:
            # fallback if the theme has no image for this terrain
            color = TERRAIN_TYPES.get(terrain, (255, 0, 255))
            pygame.draw.rect(screen, color, (x, y, TILE_SIZE, TILE_SIZE))

    def _draw_block(self, screen: pygame.Surface, block: str, x: int, y: int, horizontal: bool = True, flag_start: bool = True, flag_end: bool = True) -> None:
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
            self._draw_checkpoint(screen, x, y, horizontal, flag_start, flag_end)
        elif block.startswith("start"):
            #last param = border width so only the outline is drawn
            pygame.draw.rect(screen, BLOCK_COLORS["start"], (x, y, TILE_SIZE, TILE_SIZE), 3)

    def _draw_checkpoint(self, screen: pygame.Surface, x: int, y: int,
                         horizontal: bool, flag_start: bool, flag_end: bool) -> None:
        """Draws one checkpoint tile: a dashed line across the road and a flag at each end of the band
        horizontal: True if the band is horizontal (so the line too)
        flag_start, flag_end: True to put a flag on the left/top and right/bottom side of the tile"""
        color = BLOCK_COLORS["checkpoint"]
        cx = x + TILE_SIZE // 2
        cy = y + TILE_SIZE // 2

        #one dash then a gap of the same length
        for i in range(0, TILE_SIZE, 2 * DASH_LENGTH):
            if horizontal:
                pygame.draw.line(screen, color, (x + i, cy), (x + i + DASH_LENGTH, cy), CHECKPOINT_LINE_WIDTH)
            else:
                pygame.draw.line(screen, color, (cx, y + i), (cx, y + i + DASH_LENGTH), CHECKPOINT_LINE_WIDTH)

        if self.checkpoint_flag is None:
            return
        
        #the flags stand on the line, on the edges of the tile
        if horizontal:
            flag_y = cy - CHECKPOINT_FLAG_SIZE
            if flag_start:
                screen.blit(self.checkpoint_flag, (x, flag_y))
            if flag_end:
                screen.blit(self.checkpoint_flag, (x + TILE_SIZE - CHECKPOINT_FLAG_SIZE, flag_y))
        else:
            flag_x = cx - CHECKPOINT_FLAG_SIZE // 2
            if flag_start:
                screen.blit(self.checkpoint_flag, (flag_x, y))
            if flag_end:
                screen.blit(self.checkpoint_flag, (flag_x, y + TILE_SIZE - CHECKPOINT_FLAG_SIZE))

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

    #helper functions
    def _is_checkpoint(self, circuit: Circuit, col: int, row: int) -> bool:
        """Returns True if the tile at (col, row) exists and holds a checkpoint"""
        tile = circuit.get_tile(col, row)
        if tile is None or tile.block is None:
            return False
        return tile.block.get_name() == "checkpoint"
