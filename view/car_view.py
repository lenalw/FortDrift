import pygame
from constants import CAR_HEIGHT, CAR_WIDTH, MAX_HEALTH
from model.car import Car
from view.asset_manager import AssetManager

class CarSprite:
    """Draws one car of the model with the image of its design, turned by its angle"""

    def __init__(self, assets: AssetManager, car: Car) -> None:
        """Loads and scales the image of car.design once, raises ValueError if it does not exist"""
        # car images point up, but angle 0 means facing right in the model
        img = assets.get("cars/" + car.design)
        if img is None :
            raise ValueError (f"The design {car.design} is not found.")
        img = pygame.transform.smoothscale(img, (CAR_WIDTH, CAR_HEIGHT))
        image = pygame.transform.rotate(img, -90)

        self.image = image
        self.car = car


    def draw(self, screen: pygame.Surface) -> None:
        """Draws the car at its position in the model, turned by car.angle"""
        angle = self.car.angle
        x = self.car.x
        y = self.car.y

        #turn only the original image to keep the same image quality
        turned = pygame.transform.rotate(self.image, angle)
        # the rotated img is bigger than the original so center it on the car position
        new_pos = turned.get_rect(center = (x, y))
        screen.blit(turned, new_pos)
        self._draw_health_bar(screen, x, y)


    def _draw_health_bar(self, screen: pygame.Surface, x: float, y: float) -> None:
        """Draws a small HP bar above the car: green when healthy, then orange, then red."""
        ratio = self.car.health / MAX_HEALTH
        if ratio > 0.6:
            color = (60, 220, 90)
        elif ratio > 0.3:
            color = (255, 160, 0)
        else:
            color = (230, 50, 50)
        width, height = 36, 5
        left = int(x - width // 2)
        top = int(y - CAR_HEIGHT // 2 - 10)   # just above the car
        pygame.draw.rect(screen, (20, 12, 36), (left - 1, top - 1, width + 2, height + 2))   # dark border
        pygame.draw.rect(screen, color, (left, top, int(width * ratio), height))