"""Race rules: checkpoints, laps, winner, respawn, special effects and items of the players"""

from constants import TILE_SIZE, MAX_TRAPS
from model.item import Item, random_item

class Race:
    """Keeps track of the race: checkpoints crossed, laps, winner,
    and where each car goes back when it falls in the void."""

    def __init__(self, nb_checkpoints: int, start_tiles: list, total_laps: int = 3):
        """Starts the race: no lap, no checkpoint, each player respawns on their start tile"""
        self.nb_checkpoints = nb_checkpoints
        self.total_laps = total_laps
        nb_players = len(start_tiles)

        self.laps = [0] * nb_players
        # one set per player: ids of the checkpoints crossed during the current lap
        # (a set ignores duplicates, so staying on a checkpoint only counts once)
        self.checkpoints_passed = [set() for _ in range(nb_players)]
        self.winner: int | None = None  # index of the winning player, None while racing

        # respawn point of each player: its start tile, then its last checkpoint
        self.respawn_points = [self.tile_center(tile) for tile in start_tiles]
        # tile under each car at the previous frame, to trigger a block only when entering it
        self.current_tiles = [None] * nb_players
        # one set per player: actions forbidden by special blocks, ex: {"left", "right"}
        self.blocked_actions = [set() for _ in range(nb_players)]
        # item held by each player, None if they have no item
        self.items: list[Item | None] = [None] * nb_players
        # traps (banana, bomb, oil) each player can still drop during this race
        self.traps_left = [MAX_TRAPS] * nb_players
    @staticmethod
    def tile_center(tile) -> tuple[float, float]:
        """Returns the pixel position of the center of a tile."""
        return (tile.col * TILE_SIZE + TILE_SIZE // 2,
                tile.row * TILE_SIZE + TILE_SIZE // 2)

    def enter_tile(self, player: int, car, tile) -> None:
        """Called every frame with the tile under the car.
        The block effect is applied only on the first frame on this tile."""
        if tile is self.current_tiles[player]:
            return
        self.current_tiles[player] = tile
        if tile.block is not None:
            tile.block.on_car_enter(player, car, tile, self)

    def validate_checkpoint(self, player: int, checkpoint_id: int, tile) -> None:
        """Saves the checkpoint as crossed and makes it the new respawn point."""
        self.checkpoints_passed[player].add(checkpoint_id)
        self.respawn_points[player] = self.tile_center(tile)
        self.clear_effects(player)  # a checkpoint cancels the special block effects
   
    def cross_finish(self, player: int) -> None:
        """Adds a lap only if every checkpoint was crossed since the last lap."""
        if len(self.checkpoints_passed[player]) < self.nb_checkpoints:
            return
        self.laps[player] += 1
        self.checkpoints_passed[player].clear()  # the next lap starts from zero
        # the first player to finish wins, the second one cannot replace them
        if self.laps[player] >= self.total_laps and self.winner is None:
            self.winner = player

    def respawn(self, player: int, car) -> None:
        """Sends the car back to its last checkpoint (or start) with no speed."""
        car.x, car.y = self.respawn_points[player]
        car.speed = 0.0
        self.current_tiles[player] = None  # so the tile is "entered" again
        self.clear_effects(player)  # going back to a checkpoint cancels the effects too

    def block_actions(self, player: int, actions: set[str]) -> None:
        """Forbids some actions to a player until the next checkpoint or reset block."""
        self.blocked_actions[player] |= actions  # |= adds the new actions to the set

    def clear_effects(self, player: int) -> None:
        """Removes every special block effect of a player."""
        self.blocked_actions[player].clear()

    def is_blocked(self, player: int, action: str) -> bool:
        """Returns True if a special block forbids this action to the player."""
        return action in self.blocked_actions[player]

    def give_random_item(self, player: int) -> None:
        """Gives a random item to the player, only if they don't already hold one."""
        if self.items[player] is None:
            self.items[player] = random_item()

    def take_item(self, player: int) -> Item | None:
        """Removes the item of the player and returns it (None if they had no item)."""
        item = self.items[player]
        self.items[player] = None
        return item
    
    
    def use_trap(self, player: int) -> bool:
        """Uses one trap of the player. Returns False if they have no trap left."""
        if self.traps_left[player] == 0:
            return False
        self.traps_left[player] -= 1
        return True
   
   
    def is_finished(self) -> bool:
        """Returns True once a player has won."""
        return self.winner is not None