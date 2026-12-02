import random
from abc import ABC, abstractmethod

from constants import RARITY_WEIGHTS, STAR_DURATION, DROP_DISTANCE, BOMB_DELAY, SHELL_BOMB_DELAY
from model.block import BOOST_SPEED
from model.track_object import BananaPeel, Bomb


class Item(ABC):
    """An item a player picks on an item block and uses with their item key.
    rarity decides how often it comes out of an item block (see RARITY_WEIGHTS)."""

    rarity: str = "common"

    @abstractmethod
    def get_name(self) -> str:
        """Returns the item name, also the name of its image in assets/items/"""

    @abstractmethod
    def use(self, player: int, game) -> None:
        """Applies the effect of the item, used by the given player (game is the GameModel)."""


def behind(car, distance: float) -> tuple[float, float]:
    """Returns the position at this distance behind the car (where it drops banana and bomb)."""
    fx, fy = car.get_forward_vector()
    return car.x - fx * distance, car.y - fy * distance


class Mushroom(Item):
    """Mushroom: a boost of speed, like a boost block."""

    rarity = "common"

    def get_name(self) -> str:
        return "mushroom"

    def use(self, player, game):
        car = game.cars[player]
        car.speed = max(car.speed, BOOST_SPEED)


class Banana(Item):
    """Banana: drops a banana peel behind the car, the next car on it is slowed down."""

    rarity = "common"

    def get_name(self) -> str:
        return "banana"

    def use(self, player, game):
        x, y = behind(game.cars[player], DROP_DISTANCE)
        game.track_objects.append(BananaPeel(x, y))


class BombItem(Item):
    """Bomb: drops a bomb behind the car, it explodes after a short time and stops the cars around."""

    rarity = "rare"

    def get_name(self) -> str:
        return "bomb"

    def use(self, player, game):
        x, y = behind(game.cars[player], DROP_DISTANCE)
        game.track_objects.append(Bomb(x, y, BOMB_DELAY))