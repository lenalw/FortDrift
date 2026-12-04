"""Circuit: the grid of tiles read from a circuit file"""

from model.road_tile import RoadTile
from model.block import create_block, Checkpoint 
from constants import TILE_SIZE, LETTER_TO_TERRAIN, LETTER_TO_BLOCK


class Circuit:
    """Grid of RoadTile (grid[row][col]) read from a circuit file, with helpers to find a tile"""

    def __init__(self,  grid: list[list[RoadTile]]):
        """Keeps the grid and its size in tiles"""
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    @classmethod
    def from_file(cls, path) -> "Circuit":
        """Builds a circuit from a text file, one letter per tile.
        A block letter (start, finish, boost...) is placed on a road tile"""
        grid = []
        with open(path) as file:
            for row_idx, line in enumerate(file.read().splitlines()):
                row = []
                for col_idx, letter in enumerate(line):
                    tile = RoadTile(col=col_idx, row=row_idx)
                    if letter in LETTER_TO_BLOCK:
                        tile.block = create_block(LETTER_TO_BLOCK[letter])
                    else:
                        tile.terrain = LETTER_TO_TERRAIN[letter]
                    row.append(tile)
                grid.append(row)
                circuit = cls(grid=grid)
        circuit.group_checkpoints()
        return circuit

    def group_checkpoints(self) -> None:
        """Gives the same checkpoint_id to checkpoint tiles that touch each other,
        so a checkpoint 2 tiles wide counts as ONE checkpoint.
        Sets self.nb_checkpoints to the number of groups found."""
        next_id = 0
        for row in self.grid:
            for tile in row:
                # a checkpoint tile without id starts a new group
                if isinstance(tile.block, Checkpoint) and tile.block.checkpoint_id == -1:
                    self._spread_checkpoint_id(tile, next_id)
                    next_id += 1
        self.nb_checkpoints = next_id

    def _spread_checkpoint_id(self, first_tile: RoadTile, checkpoint_id: int) -> None:
        """Flood fill: gives checkpoint_id to first_tile and every checkpoint tile connected to it."""
        to_visit = [first_tile]
        while to_visit:
            tile = to_visit.pop()
            if not isinstance(tile.block, Checkpoint) or tile.block.checkpoint_id != -1:
                continue  # not a checkpoint, or already in a group
            tile.block.checkpoint_id = checkpoint_id
            # the 4 neighbours (up, down, left, right)
            for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                neighbour = self.get_tile(tile.col + dc, tile.row + dr)
                if neighbour is not None:
                    to_visit.append(neighbour)

    def find_block(self, block: str) -> RoadTile | None:
        """Returns the first tile holding the given block or None"""
        for row in self.grid:
            for tile in row:
                if tile.block is not None and tile.block.get_name()== block :
                    return tile
        return None

    def get_tile(self, col: int, row: int) -> RoadTile | None:
        """Returns the tile at this column and row, or None outside the circuit"""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:
        """Returns the tile under this pixel, or None outside the circuit"""
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        """Returns the width of the circuit in pixels"""
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Returns the height of the circuit in pixels"""
        return self.rows * TILE_SIZE
