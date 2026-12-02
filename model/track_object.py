import math
from abc import ABC, abstractmethod

from constants import BANANA_SPEED_KEPT, TRAP_RADIUS, BOMB_RADIUS, BOMB_DAMAGE, EXPLOSION_DURATION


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