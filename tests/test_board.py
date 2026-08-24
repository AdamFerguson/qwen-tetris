"""Tests for the playfield: locking, line clears, bounds."""

from tetris.board import Board
from tetris.constants import COLS, ROWS


def test_lock_places_cells():
    board = Board()
    assert board.lock([(0, 19), (1, 19)], "J")
    assert board.grid[19][0] == "J"
    assert board.grid[19][1] == "J"


def test_lock_above_top_reports_top_out():
    board = Board()
    assert board.lock([(0, -1)], "J") is False


def test_clear_lines_full_row():
    board = Board()
    board.lock([(x, 19) for x in range(COLS)], "I")
    assert board.clear_lines() == 1
    assert all(cell is None for cell in board.grid[19])


def test_clear_lines_multiple_rows_drop_down():
    board = Board()
    board.lock([(0, 16)], "L")
    for row in range(17, 20):
        board.lock([(x, row) for x in range(COLS)], "Z")
    assert board.clear_lines() == 3
    # The lone L cell, which was 3 rows above the full rows, drops to the floor.
    assert board.grid[19][0] == "L"
    assert sum(1 for row in board.grid for cell in row if cell is not None) == 1


def test_clear_lines_partial_row_is_untouched():
    board = Board()
    board.lock([(x, 19) for x in range(COLS - 1)], "J")
    assert board.clear_lines() == 0


def test_fits_respects_bounds_and_occupancy():
    board = Board()
    assert board.fits([(0, 19)])
    assert not board.fits([(-1, 0)])
    assert not board.fits([(COLS, 0)])
    assert not board.fits([(0, ROWS)])
    assert board.fits([(0, -1)])  # above the field is free
    board.lock([(3, 5)], "S")
    assert not board.fits([(3, 5)])
