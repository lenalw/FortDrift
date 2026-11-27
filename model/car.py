import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, CAR_FRICTION, CAR_BRAKE, CAR_MAX_REVERSE,CAR_TURN_SPEED,
    CAR_MAX_SPEED, CAR_REVERSE_ACCELERATION, CAR_SHIFT_MAX_SPEED
)

from model.terrain import Terrain, get_terrain # need to import for car physics in controller 


class Car:

    def __init__(self, start_col: int, start_row: int, design: str = "sedan/orange"):
        # design is the car image name relative to assets/cars/
        # ex: "sedan/orange"
        self.design = design
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.gear: str = "D"   # "D" = drive, "R" = reverse
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.terrain: Terrain = get_terrain("road") # car gets terrain type
        # self.sprite = self.build_sprite()
    
    def shift_gear(self) -> None: # Switches between drive and reverse, only when the car is (almost) stopped
        if abs(self.speed) > CAR_SHIFT_MAX_SPEED:
            return
        self.gear = "R" if self.gear == "D" else "D"
    
    def accelerate(self) -> None: # Pushes the car in the direction of the current gear.
        if self.gear == "D":
            self.speed = min(self.speed + CAR_ACCELERATION * self.terrain.traction, CAR_MAX_SPEED)
        else:
            self.speed = max(self.speed - CAR_REVERSE_ACCELERATION * self.terrain.traction, -CAR_MAX_REVERSE)

    def brake(self) -> None: # Slows the car down toward 0 without ever changing its direction
        force = CAR_BRAKE * self.terrain.traction
        if self.speed > 0:
            self.speed = max(self.speed - force, 0.0)
        else:
            self.speed = min(self.speed + force, 0.0)

    def turn(self, direction):
        if self.speed == 0:
            return                          # can't turn while stopped
        sign = 1 if self.speed > 0 else -1  # steering flips when reversing
        self.angle += direction * CAR_TURN_SPEED * sign

    def update(self, terrain: Terrain) -> None:
        self.terrain = terrain # needs terrain reference
        rad = math.radians(self.angle)
        self.x += self.speed * math.cos(rad)
        self.y -= self.speed * math.sin(rad)   # minus because screen y points down
        self.speed *= CAR_FRICTION             # slows down when no key is held

  
## ~~ Lena : for now I'm commenting these but i'll delete them cuz the visuals are taken care of in /view/car_view c:

    #def build_sprite(self) -> pygame.Surface:
    #    surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
    #    pygame.draw.rect(surf, (255, 0, 0), (0, 0, CAR_WIDTH,
    #                     CAR_HEIGHT), border_radius=5)
    #    return surf
#
    #def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
    #    rotated = pygame.transform.rotate(self.sprite, -self.angle)
    #    rect = rotated.get_rect(center=(int(self.x), int(self.y)))
    #    return rotated, rect
