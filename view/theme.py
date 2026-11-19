from abc import ABC, abstractmethod

class Theme(ABC):
    def __init__(self, assets):
        self.tile_images = dict()
        self.assets = assets

    def get_tile_image(self, terrain):
        return self.tile_images[terrain]
    
    @abstractmethod
    def draw_decor(self, screen):
        """fonction qui permet de dessiner l'ambiance du thème"""
        pass