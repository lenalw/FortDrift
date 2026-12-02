import pygame
from model.circuit import Circuit
from view.asset_manager import AssetManager
from view.theme import Theme


class DesertTheme(Theme):
    """Desert theme: its tile images are listed in THEME_TILES["desert"] (assets/tiles/desert/)"""

    def __init__(self, assets: AssetManager) -> None:
        """Loads the desert tile images"""
        super().__init__(assets, "desert")
        self.name = "Desert"

    def draw_decor(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Nothing more to draw: the rocks, palms and cactus are already tile images"""
        pass
