from abc import ABC, abstractmethod

BOOST_SPEED = 9.0  # speed given by a boost, higher than CAR_MAX_SPEED on purpose


class Block(ABC):
    """A block placed on a tile of the circuit (checkpoint, finish line, boost, start).
    Its effect is triggered once, when a car enters the tile."""

    @abstractmethod
    def get_name(self) -> str:
        """Returns the block name used in the circuit files (see LETTER_TO_BLOCK)."""

    @abstractmethod
    def on_car_enter(self, player: int, car, tile, race) -> None:
        """Applies the effect of the block to the car of the given player."""


class Checkpoint(Block):
    """Checkpoint: every checkpoint must be crossed before the finish line counts a lap.
    Adjacent checkpoint tiles share the same checkpoint_id (see Circuit.group_checkpoints)."""

    def __init__(self):
        self.checkpoint_id: int = -1  # set later, when the circuit is fully read

    def get_name(self) -> str:
        return "checkpoint"

    def on_car_enter(self, player, car, tile, race):
        race.validate_checkpoint(player, self.checkpoint_id, tile)


class Finish(Block):
    """Finish line: adds a lap if all the checkpoints were crossed."""

    def get_name(self) -> str:
        return "finish"

    def on_car_enter(self, player, car, tile, race):
        race.cross_finish(player)


class Boost(Block):
    """Boost: gives the car a burst of speed in the direction it is going."""

    def get_name(self) -> str:
        return "boost"

    def on_car_enter(self, player, car, tile, race):
        if car.speed >= 0:
            car.speed = max(car.speed, BOOST_SPEED)
        else:
            # reversing on a boost pushes the car backward
            car.speed = min(car.speed, -BOOST_SPEED)


class Start(Block):
    """Start position of a player. It has no effect during the race."""

    def __init__(self, player_number: int):
        self.player_number = player_number  # 1 or 2

    def get_name(self) -> str:
        return f"start_{self.player_number}"

    def on_car_enter(self, player, car, tile, race):
        pass


def create_block(name: str) -> Block:
    """Builds the Block object matching a block name of LETTER_TO_BLOCK."""
    if name == "checkpoint":
        return Checkpoint()
    if name == "finish":
        return Finish()
    if name == "boost":
        return Boost()
    if name.startswith("start_"):
        return Start(int(name.split("_")[1]))  # "start_2" -> 2
    raise ValueError(f"Unknown block: {name}")