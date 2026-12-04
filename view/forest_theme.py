"""Forest theme: trees, bushes and rocks"""

import pygame
from model.circuit import Circuit
from view.asset_manager import AssetManager
from view.theme import Theme


class ForestTheme(Theme):
    """Forest theme: grass, and trees, bushes and rocks on the obstacles (THEME_TILES and THEME_OBJECTS["forest"])"""

    def __init__(self, assets: AssetManager) -> None:
        """Loads the forest images"""
        super().__init__(assets, "forest")
        self.name = "Forest"

    def draw_decor(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Draws the objects of the theme (THEME_OBJECTS["forest"]) on the obstacles"""
        self._draw_objects(screen, circuit)
