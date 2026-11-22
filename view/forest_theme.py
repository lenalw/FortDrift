from view.theme import Theme


class ForestTheme(Theme):
    """Forest theme: its tile images are in assets/tiles/forest/"""

    def __init__(self, assets):
        """Loads the forest tile images"""
        super().__init__(assets, "forest")
        self.name = "Forest"

    def draw_decor(self, screen):
        """Draws the ambiance of the forest theme"""
        pass
