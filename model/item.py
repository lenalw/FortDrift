"""Items picked on an item block and what they do when a player uses them"""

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
        """Returns "mushroom" (name of its image)"""
        return "mushroom"

    def use(self, player, game):
        """Gives the car of the player a boost of speed"""
        car = game.cars[player]
        car.speed = max(car.speed, BOOST_SPEED)


class Banana(Item):
    """Banana: drops a banana peel behind the car, the next car on it is slowed down."""

    rarity = "common"

    def get_name(self) -> str:
        """Returns "banana" (name of its image)"""
        return "banana"

    def use(self, player, game):
        """Drops a banana peel behind the car of the player"""
        x, y = behind(game.cars[player], DROP_DISTANCE)
        game.track_objects.append(BananaPeel(x, y))


class BombItem(Item):
    """Bomb: drops a bomb behind the car, it explodes after a short time and stops the cars around."""

    rarity = "rare"

    def get_name(self) -> str:
        """Returns "bomb" (name of its image)"""
        return "bomb"

    def use(self, player, game):
        """Drops a bomb behind the car of the player"""
        x, y = behind(game.cars[player], DROP_DISTANCE)
        game.track_objects.append(Bomb(x, y, BOMB_DELAY))


class Star(Item):
    """Star: the car is invulnerable for 10 seconds (no damage, no banana, no bomb)."""

    rarity = "epic"

    def get_name(self) -> str:
        """Returns "star" (name of its image)"""
        return "star"

    def use(self, player, game):
        """Makes the car of the player invulnerable for STAR_DURATION frames"""
        game.cars[player].invincible_frames = STAR_DURATION


class BlueShell(Item):
    """Blue shell (a rocket in our game): drops a bomb right on the opponent."""

    rarity = "legendary"

    def get_name(self) -> str:
        """Returns "rocket" (the name of its image)"""
        return "rocket"

    def use(self, player, game):
        """Drops a bomb that explodes quickly right on the opponent"""
        opponent = game.cars[1 - player]  # 2 players: the other one is 1 - player
        game.track_objects.append(Bomb(opponent.x, opponent.y, SHELL_BOMB_DELAY))


ITEM_CLASSES: list[type[Item]] = [Mushroom, Banana, BombItem, Star, BlueShell]


def random_item() -> Item:
    """Returns a new random item: common items come out often, legendary ones rarely."""
    weights = [RARITY_WEIGHTS[item_class.rarity] for item_class in ITEM_CLASSES]
    item_class = random.choices(ITEM_CLASSES, weights=weights)[0]
    return item_class()