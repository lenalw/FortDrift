import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, CAR_BRAKE, CAR_MAX_REVERSE,CAR_TURN_SPEED,
    CAR_MAX_SPEED, CAR_REVERSE_ACCELERATION
)

from model.terrain import Terrain, get_terrain # need to import for car physics in controller 


class Car:

    def __init__(self, start_col: int, start_row: int, design: str = "sedan/orange"):
        # design is the car image name relative to assets/cars/
        # ex: "sedan/orange"
        self.design = design
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.vx: float = 0.0   # velocity in pixels per frame: where the car is actually going
        self.vy: float = 0.0
        self.angle: float = 0.0   # heading in degrees: where the car is pointing
        self.terrain: Terrain = get_terrain("road") # car gets terrain type
        # self.sprite = self.build_sprite()

    def get_forward_vector(self) -> tuple[float, float]: # the unit vector pointing along the car's heading, in screen coordinates
        rad = math.radians(self.angle)
        return math.cos(rad), -math.sin(rad)   # minus because screen y points down

    def get_forward_speed(self) -> float: # Part of the velocity along the heading (negative = moving backward)
        fx, fy = self.get_forward_vector()
        return self.vx * fx + self.vy * fy

    def get_sideways_speed(self) -> float:
        """Part of the velocity across the heading (positive = sliding to the car's left)."""
        fx, fy = self.get_forward_vector()
        return self.vx * fy - self.vy * fx

    def set_velocity(self, forward: float, sideways: float) -> None: # Rebuilds vx, vy from a part along the heading and a part across it
        fx, fy = self.get_forward_vector()
        self.vx = forward * fx + sideways * fy
        self.vy = forward * fy - sideways * fx

    @property # Speed along the heading, kept so other code can read car.speed
    def speed(self) -> float:
        return self.get_forward_speed()

    @speed.setter # Setting car.speed points the whole velocity along the heading (no sliding)
    def speed(self, value: float) -> None:
        self.set_velocity(value, 0.0)

    def accelerate(self) -> None: # Engine pushes the car forward, up to its top speed
        forward = min(self.get_forward_speed() + CAR_ACCELERATION * self.terrain.traction, CAR_MAX_SPEED)
        self.set_velocity(forward, self.get_sideways_speed())

    def reverse(self) -> None: # Engine pushes the car backward, weaker and slower than forward
        forward = max(self.get_forward_speed() - CAR_REVERSE_ACCELERATION * self.terrain.traction, -CAR_MAX_REVERSE)
        self.set_velocity(forward, self.get_sideways_speed())

    def brake(self) -> None: # Slows the car down toward 0 without ever changing its direction
        forward = self.get_forward_speed()
        force = CAR_BRAKE * self.terrain.traction
        if forward > 0:
            forward = max(forward - force, 0.0)
        else:
            forward = min(forward + force, 0.0)
        self.set_velocity(forward, self.get_sideways_speed())

    def turn(self, direction):
        forward = self.get_forward_speed()
        if forward == 0:
            return                          # can't turn while stopped
        sign = 1 if forward > 0 else -1     # steering flips when reversing
        self.angle += direction * CAR_TURN_SPEED * sign

    def update(self, terrain: Terrain) -> None:
        # applies ground friction and tire grip, then moves the car by its velocity.
        self.terrain = terrain # remembered so accelerate/brake use its traction
        forward = self.get_forward_speed() * terrain.ground_friction
        sideways = 0.0   # tires grip completely for now: the car can't slide sideways
        self.set_velocity(forward, sideways)
        self.x += self.vx
        self.y += self.vy   # no minus here: vy is already in screen coordinates

  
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
