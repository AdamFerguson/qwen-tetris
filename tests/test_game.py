"""Tests for the core game engine: scoring, bag, hold, gravity, lock delay."""

from tetris.constants import COLS, LOCK_DELAY_MS
from tetris.game import GAME_OVER, PAUSED, PLAYING, Game
from tetris.pieces import PIECES, spawn_xy


def test_first_seven_pieces_form_a_bag():
    game = Game()
    keys = [game.current.key] + game.queue_preview(6)
    assert sorted(keys) == sorted(PIECES)


def test_hard_drop_scores_and_locks():
    game = Game(sequence=["O", "I"])
    x, y = spawn_xy("O")
    game.hard_drop()
    # O spawns at y=-1 and rests with its bottom row on row 19 -> 19 rows down.
    assert game.score == (18 - y) * 2
    assert game.status == PLAYING
    assert game.board.grid[19][x] == "O"
    assert game.board.grid[18][x] == "O"
    assert game.current.key == "I"


def test_single_line_clear_scoring():
    game = Game(sequence=["O", "Z"])
    x, y = spawn_xy("O")
    for col in range(COLS):
        if col not in (x, x + 1):
            game.board.grid[19][col] = "Z"
    game.hard_drop()
    assert game.lines == 1
    assert game.score == (18 - y) * 2 + 100
    assert game.level == 0
    # The O row that sat above the cleared line falls down to row 19.
    for col in range(COLS):
        if col in (x, x + 1):
            assert game.board.grid[19][col] == "O"
        else:
            assert game.board.grid[19][col] is None
    assert all(cell is None for cell in game.board.grid[18])


def test_tetris_scoring():
    game = Game(sequence=["I", "T"])
    x, y = spawn_xy("I")
    assert game.rotate(1)  # stand the I piece vertical
    col = x + 2  # vertical I occupies the middle column of its 4x4 box
    for row in range(16, 20):
        for c in range(COLS):
            if c == col:
                continue
            game.board.grid[row][c] = "J"
    game.hard_drop()
    assert game.lines == 4
    # Vertical I rests with its bottom cell on row 19 -> rests at y=16.
    assert game.score == (16 - y) * 2 + 800


def test_combo_bonus():
    game = Game(sequence=["O"] * 3)
    for _ in range(3):
        x, _ = spawn_xy("O")
        for col in range(COLS):
            if col not in (x, x + 1):
                game.board.grid[19][col] = "Z"
        game.hard_drop()
        assert game.status == PLAYING
    # hard drops: 19 + 18 + 17 rows (each cycle leaves one more O row behind)
    # -> 108; lines: 300; combos: 50 + 100
    assert game.combo == 3
    assert game.score == 108 + 300 + 150


def test_level_up_after_ten_lines():
    game = Game(sequence=["O"] * 10)
    for _ in range(10):
        x, _ = spawn_xy("O")
        for col in range(COLS):
            if col not in (x, x + 1):
                game.board.grid[19][col] = "Z"
        game.hard_drop()
        assert game.status == PLAYING
    assert game.lines == 10
    assert game.level == 1


def test_hold_swaps_pieces():
    game = Game(sequence=["I", "T", "S"])
    assert game.current.key == "I"
    game.hold()
    assert game.current.key == "T"
    assert game.held == "I"
    assert not game.can_hold
    game.hold()  # second hold in the same drop is ignored
    assert game.current.key == "T"
    assert game.held == "I"
    game.hard_drop()
    assert game.can_hold  # hold is available again for the next piece


def test_hold_with_empty_slot():
    game = Game(sequence=["I", "T", "S", "Z", "J", "L", "O"])
    game.hold()
    assert game.held == "I"
    assert game.current.key == "T"
    game.hard_drop()  # locks T, next queue piece (S) spawns
    game.hold()  # puts S in the slot, brings back the held I
    assert game.current.key == "I"
    assert game.held == "S"


def test_game_over_when_spawn_collides():
    game = Game(sequence=["I", "O"])
    # Block the spawn area (O's columns 4/5, row 0) without completing a row,
    # so locking the I does not clear anything.
    for col in (0, 1, 2, 4, 5, 6):
        game.board.grid[0][col] = "J"
    game.hard_drop()  # I lands at the bottom, O spawn then collides
    assert game.status == GAME_OVER
    assert game.move(1) is False
    assert game.tick(LOCK_DELAY_MS * 2) is None


def test_game_over_when_locking_above_the_field():
    game = Game(sequence=["T", "I"])
    for row in range(1, 20):
        for col in range(COLS):
            if col in (3, 4, 5):
                continue
            game.board.grid[row][col] = "J"
    game.tick(LOCK_DELAY_MS)  # T cannot fall and locks with its top row hidden
    assert game.status == GAME_OVER


def test_soft_drop_moves_and_scores():
    game = Game(sequence=["O", "I"])
    y0 = game.current.y
    assert game.soft_drop() is True
    assert game.current.y == y0 + 1
    assert game.score == 1


def test_ghost_cells_rest_on_the_floor():
    game = Game(sequence=["T", "I"])
    rows = {y for _, y in game.ghost_cells()}
    # T at spawn spans two rows: its bottom row must rest exactly on the floor.
    assert max(rows) == 19
    assert min(rows) == 18


def test_ghost_cells_track_rotations():
    game = Game(sequence=["I", "O"])
    assert game.rotate(1)  # stand the I up: spans four rows
    rows = {y for _, y in game.ghost_cells()}
    assert max(rows) == 19 and min(rows) == 16


def test_ghost_cells_stop_on_a_stack():
    game = Game(sequence=["T", "I"])
    x, _ = spawn_xy("T")
    for col in (x, x + 1, x + 2):
        game.board.grid[17][col] = "J"  # block one row above the floor
    rows = {y for _, y in game.ghost_cells()}
    assert max(rows) == 16


def test_ghost_cells_of_grounded_piece_do_not_overlap_the_floor():
    game = Game(sequence=["O", "I"])
    while game.soft_drop():
        pass
    assert game.ghost_cells() == game.current.cells()


def test_gravity_falls_one_cell_per_interval():
    game = Game(sequence=["O", "I"])
    y0 = game.current.y
    game.tick(1000)  # level 0 -> one row per 1000 ms
    assert game.current.y == y0 + 1
    assert game.score == 0  # gravity does not score


def test_lock_delay_locks_after_timeout():
    game = Game(sequence=["O", "I"])
    while game.soft_drop():
        pass
    game.tick(LOCK_DELAY_MS - 1)
    assert game.current.key == "O"
    game.tick(1)
    assert game.current.key == "I"


def test_move_on_ground_resets_lock_delay():
    game = Game(sequence=["O", "I"])
    while game.soft_drop():
        pass
    game.tick(400)
    assert game.current.key == "O"
    assert game.move(1) is True  # successful move resets the lock timer
    game.tick(400)
    assert game.current.key == "O"
    game.tick(101)
    assert game.current.key == "I"


def test_pause_freezes_the_game():
    game = Game(sequence=["O", "I"])
    game.toggle_pause()
    assert game.status == PAUSED
    y0 = game.current.y
    game.tick(10_000)
    assert game.current.y == y0
    assert game.move(1) is False
    game.toggle_pause()
    assert game.status == PLAYING
