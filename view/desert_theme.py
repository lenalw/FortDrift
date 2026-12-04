"""Desert theme: sand with a few cactus and palms"""

import pygame
from model.circuit import Circuit
from view.asset_manager import AssetManager
from view.theme import Theme


class DesertTheme(Theme):
    """Desert theme: mostly sand, with a few palms and cactus (THEME_TILES and THEME_OBJECTS["desert"])"""

    def __init__(self, assets: AssetManager) -> None:
        """Loads the desert images"""
        super().__init__(assets, "desert")
        self.name = "Desert"

    def draw_decor(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Draws the objects of the theme (THEME_OBJECTS["desert"]) on the obstacles"""
        self._draw_objects(screen, circuit)
