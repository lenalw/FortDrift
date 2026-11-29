import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, CAR_BRAKE, CAR_MAX_REVERSE,CAR_TURN_SPEED,
    CAR_MAX_SPEED, CAR_REVERSE_ACCELERATION,CAR_COLLISION_RADIUS, WALL_BOUNCE, CAR_AIR_DRAG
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
        self.is_drifting: bool = False   # True while the tires slide sideways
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

    def update(self, terrain_at) -> None:
        """Applies ground friction, tire grip or drift, and air drag, then moves the car.
        terrain_at(x, y) returns the Terrain at any pixel position of the circuit."""
        self.terrain = terrain_at(self.x, self.y)  # remembered so accelerate/brake use its traction
        forward = self.get_forward_speed() * self.terrain.ground_friction
        sideways = self.get_sideways_speed() # now has sideways speed 

        # grip or drift: the tires can only cancel a small sideways speed
        if abs(sideways) < self.terrain.drift_threshold:
            sideways = 0.0
            self.is_drifting = False
        else:
            sideways *= 1 - self.terrain.drift_friction   # the car slides, slowed by the ground
            self.is_drifting = True
        self.set_velocity(forward, sideways)

        # air drag: proportional to speed squared, on the whole velocity
        total_speed = math.hypot(self.vx, self.vy)
        self.vx *= 1 - CAR_AIR_DRAG * total_speed
        self.vy *= 1 - CAR_AIR_DRAG * total_speed

        self.move(terrain_at)

    def move(self, terrain_at) -> None: # moves the car by its velocity, one axis at a time, bouncing off solid terrain.
        # horizontal: look at the edge of the car on the side it is moving to
        edge_x = self.x + self.vx + math.copysign(CAR_COLLISION_RADIUS, self.vx)
        if terrain_at(edge_x, self.y).is_solid:
            self.vx = -self.vx * WALL_BOUNCE
        else:
            self.x += self.vx

        # vertical: same check, done separately so the car slides along walls
        edge_y = self.y + self.vy + math.copysign(CAR_COLLISION_RADIUS, self.vy)
        if terrain_at(self.x, edge_y).is_solid:
            self.vy = -self.vy * WALL_BOUNCE
        else:
            self.y += self.vy

  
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
