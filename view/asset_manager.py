from constants import ASSETS_DIR
import pygame

class AssetManager:
    """Charges all the images from the assets folder once, and keeps them in memory"""

    def __init__(self) -> None:
        self.elements = dict()
        for path in ASSETS_DIR.rglob("*.png"):
             name = path.relative_to(ASSETS_DIR).with_suffix("").as_posix()
             self.elements[name] = pygame.image.load(path).convert_alpha()
       

    def get(self, name: str) -> pygame.Surface | None:
        """Returns the image (Surface) associated to name or None if no image is found
        ex : 'cars/res_car'
        """
        return self.elements.get(name)
    