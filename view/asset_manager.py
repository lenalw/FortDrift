"""Loads every PNG image of assets/ once"""

from constants import ASSETS_DIR
import pygame

class AssetManager:
    """Loads all the images of the assets folder once, and keeps them in memory"""

    def __init__(self) -> None:
        """Loads every PNG under assets/, keyed by its path without the extension (ex: "cars/sedan/orange")"""
        self.elements = dict()
        for path in ASSETS_DIR.rglob("*.png"):
            name = path.relative_to(ASSETS_DIR).with_suffix("").as_posix()
            self.elements[name] = pygame.image.load(path).convert_alpha()

    def get(self, name: str) -> pygame.Surface | None:
        """Returns the image (Surface) associated to name or None if no image is found
        ex : 'cars/sedan/orange'
        """
        return self.elements.get(name)
