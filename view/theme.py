import random
from abc import ABC, abstractmethod
import pygame
from constants import TILE_SIZE, TERRAIN_TYPES, THEME_TILES
from view.asset_manager import AssetManager


class Theme(ABC):
    """Base class of a visual theme (abstract): it provides the ground images of each terrain type and draws the decor"""

    def __init__(self, assets: AssetManager, folder: str) -> None:
        """Loads the ground images of the theme from assets/tiles/<folder>/ (THEME_TILES)"""
        self.assets = assets
        self.folder = folder #also used for the circuit previews of this theme (assets/circuits/<folder>/)

        #terrain -> list of ground images, each tile of this terrain gets one of them so the circuit is less repetitive
        self.tile_variants = dict()
        theme_tiles = THEME_TILES.get(folder, dict())
        for terrain in TERRAIN_TYPES:
            names = theme_tiles.get(terrain, [terrain]) #no list: the image with the name of the terrain
            images = []
            for name in names:
                image = self.assets.get(f"tiles/{folder}/{name}")
                if image is not None:
                    images.append(pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE)))
            if images:
                self.tile_variants[terrain] = images

    def get_tile_image(self, terrain: str) -> pygame.Surface | None:
        """Returns the main image of the given terrain (the first one) or None if the theme has no image for it"""
        images = self.tile_variants.get(terrain)
        if images is None:
            return None
        return images[0]

    def get_random_tile_image(self, terrain: str) -> pygame.Surface | None:
        """Returns one of the images of the given terrain, picked at random, or None if the theme has no image for it"""
        images = self.tile_variants.get(terrain)
        if images is None:
            return None
        return random.choice(images)

    @abstractmethod
    def draw_decor(self, screen: pygame.Surface) -> None:
        """Draws the ambiance of the theme on top of the circuit"""
        pass
