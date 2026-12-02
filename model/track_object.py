import math
from abc import ABC, abstractmethod

from constants import BANANA_SPEED_KEPT, TRAP_RADIUS, BOMB_RADIUS, BOMB_DAMAGE, EXPLOSION_DURATION, OIL_SLIDE

class TrackObject(ABC):
    """Something lying on the track (banana peel, bomb), dropped by an item."""

    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.is_done = False  # True when the object must be removed from the track

    @abstractmethod
    def get_name(self) -> str:
        """Returns the name of the object image in assets/items/"""

    @abstractmethod
    def update(self, cars: list) -> None:
        """Called every frame: checks the cars around and applies the effect."""

    def distance_to(self, car) -> float:
        """Returns the distance in pixels between the object and the car."""
        return math.hypot(car.x - self.x, car.y - self.y)


class BananaPeel(TrackObject):
    """Banana peel: the first car driving on it is slowed down, then the peel disappears."""

    def get_name(self) -> str:
        return "banana"

    def update(self, cars):
        for car in cars:
            if self.distance_to(car) < TRAP_RADIUS and not car.is_invincible():
                car.speed = car.speed * BANANA_SPEED_KEPT
                self.is_done = True
                return  # only one car slips on it




class Bomb(TrackObject):
    """Bomb: explodes after delay frames, stopping and damaging every car close to it."""

    def __init__(self, x: float, y: float, delay: int):
        super().__init__(x, y)
        self.timer = delay  # frames left before the explosion
        self.explosion_timer = 0  # frames left while the explosion is shown

    def get_name(self) -> str:
        return "explosion" if self.is_exploding() else "bomb"

    def is_exploding(self) -> bool:
        return self.explosion_timer > 0

    def update(self, cars):
        if self.is_exploding():
            self.explosion_timer -= 1
            self.is_done = self.explosion_timer == 0
            return
        self.timer -= 1
        if self.timer <= 0:
            self.explode(cars)

    def explode(self, cars: list) -> None:
        """Stops and damages the cars in BOMB_RADIUS, unless they are invulnerable."""
        self.explosion_timer = EXPLOSION_DURATION
        for car in cars:
            if self.distance_to(car) < BOMB_RADIUS and not car.is_invincible():
                car.speed = 0.0
                car.take_damage(BOMB_DAMAGE)


class OilSlick(TrackObject):
    """Oil slick: the first car driving on it is pushed sideways and drifts, then the oil disappears."""

    def get_name(self) -> str:
        return "oil"

    def update(self, cars):
        for car in cars:
            if self.distance_to(car) < TRAP_RADIUS and not car.is_invincible():
                forward = car.get_forward_speed()
                car.set_velocity(forward, forward * OIL_SLIDE)
                self.is_done = True
                return  # only one car slides on it