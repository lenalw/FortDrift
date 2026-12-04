"""City theme: buildings on the walls, parks on the green spaces"""

import random
import pygame
from constants import TILE_SIZE, CITY_BUILDINGS, CITY_BUILDING_GROUND, PIXEL_SCALE
from model.circuit import Circuit
from view.asset_manager import AssetManager
from view.theme import Theme


class CityTheme(Theme):
    """City theme: roofs and parks (THEME_TILES and THEME_OBJECTS["city"]), and big buildings on the wall areas"""

    def __init__(self, assets: AssetManager) -> None:
        """Loads the city images and the building images"""
        super().__init__(assets, "city")
        self.name = "City"

        #list of (image, width, height), width and height in tiles
        self.buildings = []
        for name, (width, height) in CITY_BUILDINGS.items():
            image = self.assets.get(f"decor/city/{name}")
            if image is not None:
                # x PIXEL_SCALE like the tiles, the image is a bit bigger than its tiles because of its shadow
                image = pygame.transform.scale(image, (image.get_width() * PIXEL_SCALE, image.get_height() * PIXEL_SCALE))
                self.buildings.append((image, width, height))

        self.ground = self.assets.get(f"tiles/city/{CITY_BUILDING_GROUND}")
        if self.ground is not None:
            self.ground = pygame.transform.scale(self.ground, (TILE_SIZE, TILE_SIZE))

    def draw_decor(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Puts buildings on the wall areas big enough for them (the biggest first), then the park objects"""
        used = set() #(col, row) of the wall tiles already under a building
        for row in range(circuit.rows):
            for col in range(circuit.cols):
                #shuffled then sorted by size: the big ones are still tried first,
                #but two buildings of the same size come in a random order (not always the same one)
                random.shuffle(self.buildings)
                self.buildings.sort(key=lambda building: building[1] * building[2], reverse=True)

                for image, width, height in self.buildings:
                    if self._fits(circuit, used, col, row, width, height):
                        self._draw_building(screen, used, image, col, row, width, height)
                        break

        #trees, bushes, benches... of the parks, like the other themes
        self._draw_objects(screen, circuit)

    #helper functions
    def _fits(self, circuit: Circuit, used: set, col: int, row: int, width: int, height: int) -> bool:
        """Returns True if the width x height tiles starting at (col, row) are all walls without a building"""
        for r in range(row, row + height):
            for c in range(col, col + width):
                tile = circuit.get_tile(c, r)
                if tile is None or tile.terrain != "wall" or (c, r) in used:
                    return False
        return True

    def _draw_building(self, screen: pygame.Surface, used: set, image: pygame.Surface,
                       col: int, row: int, width: int, height: int) -> None:
        """Draws the sidewalk then the building on its tiles, and marks these tiles as used"""
        for r in range(row, row + height):
            for c in range(col, col + width):
                if self.ground is not None:
                    screen.blit(self.ground, (c * TILE_SIZE, r * TILE_SIZE))
                used.add((c, r))
        screen.blit(image, (col * TILE_SIZE, row * TILE_SIZE))
