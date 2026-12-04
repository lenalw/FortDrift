"""Blocks placed on the circuit tiles (checkpoint, finish, boost, special blocks...) and their effect"""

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
        """Creates the checkpoint without id, Circuit.group_checkpoints gives it one"""
        self.checkpoint_id: int = -1  # set later, when the circuit is fully read

    def get_name(self) -> str:
        """Returns "checkpoint" (its name in the circuit files)"""
        return "checkpoint"

    def on_car_enter(self, player, car, tile, race):
        """Tells the race that the player crossed this checkpoint"""
        race.validate_checkpoint(player, self.checkpoint_id, tile)


class Finish(Block):
    """Finish line: adds a lap if all the checkpoints were crossed."""

    def get_name(self) -> str:
        """Returns "finish" (its name in the circuit files)"""
        return "finish"

    def on_car_enter(self, player, car, tile, race):
        """Tells the race that the player crossed the finish line (a lap counts only if every checkpoint was crossed)"""
        race.cross_finish(player)


class Boost(Block):
    """Boost: gives the car a burst of speed in the direction it is going."""

    def get_name(self) -> str:
        """Returns "boost" (its name in the circuit files)"""
        return "boost"

    def on_car_enter(self, player, car, tile, race):
        """Pushes the car to BOOST_SPEED in the direction it is going (forward or backward)"""
        if car.speed >= 0:
            car.speed = max(car.speed, BOOST_SPEED)
        else:
            # reversing on a boost pushes the car backward
            car.speed = min(car.speed, -BOOST_SPEED)


class Start(Block):
    """Start position of a player. It has no effect during the race."""

    def __init__(self, player_number: int):
        """Creates the start of player 1 or 2"""
        self.player_number = player_number  # 1 or 2

    def get_name(self) -> str:
        """Returns "start_1" or "start_2" (its name in the circuit files)"""
        return f"start_{self.player_number}"

    def on_car_enter(self, player, car, tile, race):
        """Does nothing, the start is only used to place the cars"""
        pass

class SpecialBlock(Block):
    """A block that forbids some actions to the car until it reaches
    a checkpoint or a reset block. Each child class only says which actions it blocks."""

    blocked: set[str] = set()  # action names, as in the input handler

    def on_car_enter(self, player, car, tile, race):
        """Forbids the actions of self.blocked to the player until a checkpoint or a reset block"""
        race.block_actions(player, self.blocked)


class SteeringLock(SpecialBlock):
    """Steering lock: the car can no longer turn."""

    blocked = {"left", "right"}

    def get_name(self) -> str:
        """Returns "steering_lock" (its name in the circuit files)"""
        return "steering_lock"

class BrakeLock(SpecialBlock):
    """Brake lock: the car can no longer brake or go backward."""

    blocked = {"brake", "reverse"}

    def get_name(self) -> str:
        """Returns "brake_lock" (its name in the circuit files)"""
        return "brake_lock"

class EngineOff(SpecialBlock):
    """Engine off: the car can no longer accelerate, it only slows down."""

    blocked = {"accelerate"}

    def get_name(self) -> str:
        """Returns "engine_off" (its name in the circuit files)"""
        return "engine_off"

class Reset(Block):
    """Reset block: cancels every special block effect."""

    def get_name(self) -> str:
        """Returns "reset" (its name in the circuit files)"""
        return "reset"

    def on_car_enter(self, player, car, tile, race):
        """Gives the player back every action blocked by a special block"""
        race.clear_effects(player)
    def get_name(self) -> str:
        return "engine_off"
class Barrel(Block):
    """Barrel obstacle: hitting it damages the car and slows it down a lot."""

    damage = 25        # HP lost
    speed_kept = 0.4   # fraction of the speed kept after the hit

    def get_name(self) -> str:
        """Returns "barrel" (its name in the circuit files)"""
        return "barrel"

    def on_car_enter(self, player, car, tile, race):
        """Damages the car and keeps only a part of its speed"""
        car.take_damage(self.damage)
        car.speed = car.speed * self.speed_kept
class Oil(Block):
    """Oil puddle: pushes the car sideways, so it starts to drift."""

    slide = 0.5   # sideways speed given, as a fraction of the forward speed

    def get_name(self) -> str:
        """Returns "oil" (its name in the circuit files)"""
        return "oil"

    def on_car_enter(self, player, car, tile, race):
        """Pushes the car sideways so it starts to drift"""
        forward = car.get_forward_speed()
        car.set_velocity(forward, forward * self.slide)

class Repair(Block):
    """Repair station: gives the car all its HP back."""

    def get_name(self) -> str:
        """Returns "repair" (its name in the circuit files)"""
        return "repair"

    def on_car_enter(self, player, car, tile, race):
        """Gives the car all its HP back"""
        car.repair()


class ItemBlock(Block):
    """Item block: gives a random item to the player, if they don't already have one."""

    def get_name(self) -> str:
        """Returns "item" (its name in the circuit files)"""
        return "item"

    def on_car_enter(self, player, car, tile, race):
        """Gives a random item to the player (nothing if they already have one)"""
        race.give_random_item(player)


# name in the circuit file -> class to build (used by create_block)
SPECIAL_BLOCKS = {"steering_lock": SteeringLock, "brake_lock": BrakeLock,
                  "engine_off": EngineOff, "reset": Reset,
                  "barrel": Barrel, "oil": Oil, "repair": Repair, "item": ItemBlock}

def create_block(name: str) -> Block:
    """Builds the Block object matching a block name of LETTER_TO_BLOCK."""
    if name == "checkpoint":
        return Checkpoint()
    if name == "finish":
        return Finish()
    if name == "boost":
        return Boost()
    if name in SPECIAL_BLOCKS:
        return SPECIAL_BLOCKS[name]()
    if name.startswith("start_"):
        return Start(int(name.split("_")[1]))  # "start_2" -> 2
    raise ValueError(f"Unknown block: {name}")