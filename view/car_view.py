"""Draws a car with its image, turned with its angle"""

import pygame
from constants import CAR_HEIGHT, CAR_WIDTH, STAR_BLINK_MS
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
        if self.car.is_invincible():
            # star: a blinking golden circle around the car
            if (pygame.time.get_ticks() // STAR_BLINK_MS) % 2 == 0:
                pygame.draw.circle(screen, (255, 220, 0), (int(x), int(y)), CAR_HEIGHT // 2 + 4, 4)
        screen.blit(turned, new_pos)


    