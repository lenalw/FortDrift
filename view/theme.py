"""Theme base class: loads the tile images of a theme and draws its objects"""

import random
from abc import ABC, abstractmethod
import pygame
from constants import TILE_SIZE, TERRAIN_TYPES, THEME_TILES, THEME_OBJECTS, PIXEL_SCALE
from model.circuit import Circuit
from view.asset_manager import AssetManager


class Theme(ABC):
    """Base class of a visual theme (abstract): it provides the ground images of each terrain type,
    and each theme must say how it draws its decor (draw_decor)"""

    def __init__(self, assets: AssetManager, folder: str) -> None:
        """Loads the ground images of the theme from assets/tiles/<folder>/ (THEME_TILES) and its objects from assets/decor/<folder>/ (THEME_OBJECTS)"""
        self.assets = assets
        self.folder = folder #also used for the circuit previews of this theme (assets/circuits/<folder>/)

        #terrain -> list of ground images, each tile of this terrain gets one of them so the circuit is less repetitive
        self.tile_variants = dict()
        theme_tiles = THEME_TILES.get(folder, dict())
        for terrain in TERRAIN_TYPES:
            names = theme_tiles.get(terrain, [terrain]) #no list: the image with the name of the terrain
            images = []
            for name in names:
                image = self.assets.get(f"tiles/{folder}/{name}")
                if image is not None:
                    images.append(pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE)))
            if images:
                self.tile_variants[terrain] = images

        #terrain -> list of objects (trees, bushes...) drawn over the ground of this terrain
        self.objects = dict()
        theme_objects = THEME_OBJECTS.get(folder, dict())
        for terrain, names in theme_objects.items():
            images = []
            for name in names:
                if name is None:
                    images.append(None) #a tile that gets None stays empty (more None = fewer objects)
                    continue
                image = self.assets.get(f"decor/{folder}/{name}")
                if image is not None:
                    images.append(self._scale_object(image))
            if images:
                self.objects[terrain] = images

    def get_tile_image(self, terrain: str) -> pygame.Surface | None:
        """Returns the main image of the given terrain (the first one) or None if the theme has no image for it"""
        images = self.tile_variants.get(terrain)
        if images is None:
            return None
        return images[0]

    def get_random_tile_image(self, terrain: str) -> pygame.Surface | None:
        """Returns one of the images of the given terrain, picked at random, or None if the theme has no image for it"""
        images = self.tile_variants.get(terrain)
        if images is None:
            return None
        return random.choice(images)

    def get_object_image(self, terrain: str) -> pygame.Surface | None:
        """Returns the main object of the given terrain (the first one) or None if this terrain has no object"""
        images = self.objects.get(terrain)
        if images is None:
            return None
        return images[0]

    @abstractmethod
    def draw_decor(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Draws the decor of the theme on top of the circuit tiles (called once per circuit)"""
        pass

    #helper functions
    def _draw_objects(self, screen: pygame.Surface, circuit: Circuit) -> None:
        """Draws one object (or nothing if None comes out) at a random place on each tile whose terrain has objects"""
        for row in circuit.grid:
            for tile in row:
                images = self.objects.get(tile.terrain)
                if images is None:
                    continue
                image = random.choice(images)
                if image is None:
                    continue #this tile stays empty
                # random place, but the whole object stays inside its tile
                x = tile.col * TILE_SIZE + random.randint(0, TILE_SIZE - image.get_width())
                y = tile.row * TILE_SIZE + random.randint(0, TILE_SIZE - image.get_height())
                screen.blit(image, (x, y))

    def _scale_object(self, image: pygame.Surface) -> pygame.Surface:
        """Scales an object like the tiles (PIXEL_SCALE), but never bigger than one tile (ex: the trees)"""
        width = image.get_width() * PIXEL_SCALE
        height = image.get_height() * PIXEL_SCALE
        biggest = max(width, height)
        if biggest > TILE_SIZE:
            #same ratio for both sides so the object is not stretched
            width = width * TILE_SIZE // biggest
            height = height * TILE_SIZE // biggest
        return pygame.transform.scale(image, (width, height))
