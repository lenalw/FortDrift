import pygame
from view.asset_manager import AssetManager
from view.theme import Theme


class ForestTheme(Theme):
    """Forest theme: its tile images are in assets/tiles/forest/"""

    def __init__(self, assets: AssetManager) -> None:
        """Loads the forest tile images"""
        super().__init__(assets, "forest")
        self.name = "Forest"

    def draw_decor(self, screen: pygame.Surface) -> None:
        """Draws the ambiance of the forest theme"""
        pass
