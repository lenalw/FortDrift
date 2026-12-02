import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE, CAR_BRAKE, CAR_MAX_REVERSE,CAR_TURN_SPEED,
    CAR_MAX_SPEED, CAR_REVERSE_ACCELERATION,CAR_COLLISION_RADIUS, WALL_BOUNCE, CAR_AIR_DRAG, HANDBRAKE_GRIP,
    CARS_BOUNCE, MIN_TURN_SPEED, FULL_TURN_SPEED, MAX_HEALTH, MIN_SPEED_FACTOR, WALL_DAMAGE,
    CAR_HIT_DAMAGE, MIN_HIT_SPEED
)

from model.terrain import Terrain, get_terrain # need to import for car physics in controller 


class Car:
    """A player's car: position, velocity and driving physics.
    The class attributes are the car's statistics: each preset (subclass) changes them."""

    display_name: str = "Classic"            # name of the preset, for the menu and the HUD
    acceleration: float = CAR_ACCELERATION   # speed gained per frame of gas (more = higher top speed)
    turn_speed: float = CAR_TURN_SPEED       # degrees of steering per frame
    brake_force: float = CAR_BRAKE           # speed removed per frame of braking
    grip: float = 1.0                        # multiplies the terrain's drift_threshold (higher = drifts less)
    mass: float = 1.0                        # in a car-to-car hit, the lighter car is pushed more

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
        self.slip: float = 0.0   # sideways speed / grip limit: above 1 the tires slide
        self.is_braking: bool = False   # set by brake(), used once by update() -> implementing drifting with brake applied
        self.health: float = MAX_HEALTH   # HP: lost when hitting walls, cars or obstacles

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

    def take_damage(self, amount: float) -> None:
        """Removes HP from the car, never below 0."""
        self.health = max(self.health - amount, 0.0)

    def hit_wall(self, speed: float) -> None:
        """Damages the car when it hits a wall at this speed (no damage for a soft touch)."""
        self.take_damage(max(abs(speed) - MIN_HIT_SPEED, 0.0) * WALL_DAMAGE)

    def repair(self) -> None:
        """Gives the car all its HP back."""
        self.health = MAX_HEALTH

    def get_max_speed(self) -> float:
        """Top speed of the car: full at MAX_HEALTH, MIN_SPEED_FACTOR of it at 0 HP."""
        health_ratio = self.health / MAX_HEALTH   # 1.0 = new car, 0.0 = broken car
        return CAR_MAX_SPEED * (MIN_SPEED_FACTOR + (1 - MIN_SPEED_FACTOR) * health_ratio)

    def accelerate(self) -> None: # Engine pushes the car forward, up to its top speed
        forward = min(self.get_forward_speed() + self.acceleration * self.terrain.traction, self.get_max_speed())
        self.set_velocity(forward, self.get_sideways_speed())

    def reverse(self) -> None: # Engine pushes the car backward, weaker and slower than forward
        forward = max(self.get_forward_speed() - CAR_REVERSE_ACCELERATION * self.terrain.traction, -CAR_MAX_REVERSE)
        self.set_velocity(forward, self.get_sideways_speed())

    def brake(self) -> None: # Slows the car down toward 0 without ever changing its direction
        self.is_braking = True
        forward = self.get_forward_speed()
        force = self.brake_force * self.terrain.traction
        if forward > 0:
            forward = max(forward - force, 0.0)
        else:
            forward = min(forward + force, 0.0)
        self.set_velocity(forward, self.get_sideways_speed())

    def turn(self, direction: int) -> None: # new: should prevent turning of stopped car
        """Steers the car. Weaker at low speed, impossible when the car is almost stopped."""
        forward = self.get_forward_speed()
        if abs(forward) < MIN_TURN_SPEED:
            return                                            # (almost) stopped: no turning
        sign = 1 if forward > 0 else -1                       # steering flips when reversing
        strength = min(abs(forward) / FULL_TURN_SPEED, 1.0)   # 0 -> 1 as the car speeds up
        self.angle += direction * self.turn_speed * strength * sign

    def update(self, terrain_at) -> None:
        """Applies ground friction, tire grip or drift, and air drag, then moves the car.
        terrain_at(x, y) returns the Terrain at any pixel position of the circuit."""
        self.terrain = terrain_at(self.x, self.y)  # remembered so accelerate/brake use its traction
        forward = self.get_forward_speed() * self.terrain.ground_friction
        sideways = self.get_sideways_speed() # now has sideways speed 
        limit = self.terrain.drift_threshold * self.grip
        
        if self.is_braking:
            limit *= HANDBRAKE_GRIP   # braking locks the wheels: less grip, easier drift
            
        self.is_braking = False       # brake() must be called again next frame
        self.slip = abs(sideways) / limit if limit > 0 else 0.0

        
        # grip or drift: the tires can only cancel a small sideways speed
        if abs(sideways) < limit:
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
            self.hit_wall(self.vx)   # the harder the hit, the more HP lost
            self.vx = -self.vx * WALL_BOUNCE
        else:
            self.x += self.vx

        # vertical: same check, done separately so the car slides along walls
        edge_y = self.y + self.vy + math.copysign(CAR_COLLISION_RADIUS, self.vy)
        if terrain_at(self.x, edge_y).is_solid:
            self.hit_wall(self.vy)
            self.vy = -self.vy * WALL_BOUNCE
        else:
            self.y += self.vy

  
    def collide_with(self, other: "Car", terrain_at) -> None:
        """Bounce between two cars: they exchange speed along the line between their centers,
        the lighter car is pushed more. A side hit can make a car drift (see update)."""
        dx, dy = other.x - self.x, other.y - self.y
        distance = math.hypot(dx, dy)
        min_distance = 2 * CAR_COLLISION_RADIUS
        if distance >= min_distance or distance == 0:
            return                                   # not touching
        nx, ny = dx / distance, dy / distance        # unit vector from self to other

        # push them apart so they don't stay stuck inside each other (never into a wall)
        overlap = min_distance - distance
        total_mass = self.mass + other.mass
        self.push(-nx * overlap * other.mass / total_mass, -ny * overlap * other.mass / total_mass, terrain_at)
        other.push(nx * overlap * self.mass / total_mass, ny * overlap * self.mass / total_mass, terrain_at)

        # speed at which they come toward each other, along the hit direction
        closing = (self.vx - other.vx) * nx + (self.vy - other.vy) * ny
        if closing <= 0:
            return                                   # already moving apart
        impulse = (1 + CARS_BOUNCE) * closing / (1 / self.mass + 1 / other.mass)
        self.vx -= impulse / self.mass * nx
        self.vy -= impulse / self.mass * ny
        other.vx += impulse / other.mass * nx
        other.vy += impulse / other.mass * ny
        # both cars are damaged by the hit
        self.take_damage(impulse * CAR_HIT_DAMAGE)
        other.take_damage(impulse * CAR_HIT_DAMAGE)
    
    
    def push(self, dx: float, dy: float, terrain_at) -> None:
        """Moves the car by (dx, dy) unless that would put it inside solid terrain."""
        if not terrain_at(self.x + dx, self.y + dy).is_solid:
            self.x += dx
            self.y += dy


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


class Speedster(Car):
    """Fast and quick to accelerate, but slides easily and needs room to brake."""
    display_name = "Speedster"
    acceleration = 0.065
    turn_speed = 2.6
    brake_force = 0.09
    grip = 0.8
    mass = 0.9


class Handler(Car):
    """Slower, but turns sharply, brakes hard and holds the road."""
    display_name = "Handler"
    acceleration = 0.045
    turn_speed = 3.6
    brake_force = 0.12
    grip = 1.4
    mass = 1.0


class Drifter(Car):
    """Average speed with loose tires: slides in almost every corner."""
    display_name = "Drifter"
    acceleration = 0.055
    turn_speed = 3.4
    brake_force = 0.1
    grip = 0.6
    mass = 1.1


class Heavy(Car):
    """Big vehicle: slow to speed up and to turn, but very stable."""
    display_name = "Heavy"
    acceleration = 0.04
    turn_speed = 2.4
    brake_force = 0.08
    grip = 1.6
    mass = 1.8


# car type folder in assets/cars -> preset used for its stats (types not listed are a Classic Car)
CAR_CLASSES_BY_TYPE: dict[str, type[Car]] = {
    "supercar": Speedster,
    "compact": Handler,
    "muscle": Drifter,
    "firetruck": Heavy,
    "van": Heavy,
    "pickup": Heavy,
    "limousine": Heavy,
}


def get_car_class(design: str) -> type[Car]:
    """Returns the preset matching a car design, ex: "supercar/red" -> Speedster."""
    car_type = design.split("/")[0]
    return CAR_CLASSES_BY_TYPE.get(car_type, Car)