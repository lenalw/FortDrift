import pygame
from view.asset_manager import AssetManager
from view.theme import Theme


class CityTheme(Theme):
    """City theme: its tile images are in assets/tiles/city/"""

    def __init__(self, assets: AssetManager) -> None:
        """Loads the city tile images"""
        super().__init__(assets, "city")
        self.name = "Cyberpunk City"

    def draw_decor(self, screen: pygame.Surface) -> None:
        """Draws the ambiance of the city theme"""
        pass
