"""The 10x20 playfield and its collision / line-clear rules."""

from .constants import COLS, ROWS


class Board:
    def __init__(self) -> None:
        self.grid: list[list[str | None]] = [[None] * COLS for _ in range(ROWS)]

    def is_occupied(self, x: int, y: int) -> bool:
        """True if a cell at (x, y) is out of bounds or filled.

        Rows above the visible field (y < 0) are treated as free space so
        pieces can spawn partially hidden, like guideline Tetris.
        """
        if x < 0 or x >= COLS or y >= ROWS:
            return True
        if y < 0:
            return False
        return self.grid[y][x] is not None

    def fits(self, cells) -> bool:
        return not any(self.is_occupied(x, y) for x, y in cells)

    def lock(self, cells, key: str) -> bool:
        """Write cells into the grid.

        Returns False if any cell sits above the visible field, which is a
        top-out (game over).
        """
        above = False
        for x, y in cells:
            if y < 0:
                above = True
                continue
            self.grid[y][x] = key
        return not above

    def clear_lines(self) -> int:
        """Remove full rows and drop the rows above.  Returns lines cleared."""
        kept = [row for row in self.grid if any(cell is None for cell in row)]
        removed = ROWS - len(kept)
        self.grid = [[None] * COLS for _ in range(removed)] + kept
        return removed
