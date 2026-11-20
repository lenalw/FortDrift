from model.road_tile import RoadTile
from constants import TILE_SIZE, LETTER_TO_TERRAIN, LETTER_TO_BLOCK


class Circuit:

    def __init__(self,  grid: list[list[RoadTile]]):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    @classmethod
    def from_file(cls, path) -> "Circuit":
        """Builds a circuit from a text file, one letter per tile.
        A block letter (start, finish, boost...) is placed on a road tile
        ~~ IDK if its the best implementation, I'm mainly doing this to test my view ~~"""
        grid = []
        with open(path) as file:
            for row_idx, line in enumerate(file.read().splitlines()):
                row = []
                for col_idx, letter in enumerate(line):
                    tile = RoadTile(col=col_idx, row=row_idx)
                    if letter in LETTER_TO_BLOCK:
                        tile.block = LETTER_TO_BLOCK[letter]
                    else:
                        tile.terrain = LETTER_TO_TERRAIN[letter]
                    row.append(tile)
                grid.append(row)
        return cls(grid=grid)

    def find_block(self, block: str) -> RoadTile | None:
        """Returns the first tile holding the given block or None"""
        for row in self.grid:
            for tile in row:
                if tile.block == block:
                    return tile
        return None

    def get_tile(self, col: int, row: int) -> RoadTile | None:
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        return self.rows * TILE_SIZE
