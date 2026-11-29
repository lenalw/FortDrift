from abc import ABC, abstractmethod
import pygame
from constants import TILE_SIZE, TERRAIN_TYPES
from view.asset_manager import AssetManager


class Theme(ABC):
    """Base class of a visual theme, it provides one image per terrain type and draws the decor"""

    def __init__(self, assets: AssetManager, folder: str) -> None:
        """Loads the tile images of the theme from assets/tiles/<folder>/<terrain>.png - I still need to update the images names tho~~ """
        self.assets = assets
        self.tile_images = dict()
        for terrain in TERRAIN_TYPES:
            image = self.assets.get(f"tiles/{folder}/{terrain}")
            if image is not None:
                self.tile_images[terrain] = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))

    def get_tile_image(self, terrain: str) -> pygame.Surface | None:
        """Returns the image of the given terrain or None if the theme has no image for it"""
        return self.tile_images.get(terrain)

    @abstractmethod
    def draw_decor(self, screen: pygame.Surface) -> None:
        """Draws the ambiance of the theme on top of the circuit"""
        pass
