from view.theme import Theme


class CityTheme(Theme):
    """City theme: its tile images are in assets/tiles/city/"""

    def __init__(self, assets):
        """Loads the city tile images"""
        super().__init__(assets, "city")
        self.name = "Cyberpunk City"

    def draw_decor(self, screen):
        """Draws the ambiance of the city theme"""
        pass
