"""Tests for piece rotation math and definitions."""

from tetris.pieces import PIECES, ROTATIONS, _BOX_SIZE, rot_ccw, rot_cw


def test_every_rotation_state_has_four_unique_cells_in_box():
    for key in PIECES:
        n = _BOX_SIZE[key]
        for state in ROTATIONS[key]:
            assert len(state) == 4
            assert len(set(state)) == 4
            for x, y in state:
                assert 0 <= x < n and 0 <= y < n


def test_rotation_cycle_is_consistent():
    for key in PIECES:
        n = _BOX_SIZE[key]
        states = ROTATIONS[key]
        assert len(states) == 4
        assert rot_cw(states[0], n) == states[1]
        assert rot_cw(states[1], n) == states[2]
        assert rot_cw(states[2], n) == states[3]
        assert rot_cw(states[3], n) == states[0]
        assert rot_ccw(states[0], n) == states[3]


def test_I_piece_rotation():
    assert ROTATIONS["I"][0] == ((0, 1), (1, 1), (2, 1), (3, 1))
    assert ROTATIONS["I"][1] == ((2, 0), (2, 1), (2, 2), (2, 3))
    assert ROTATIONS["I"][2] == ((0, 2), (1, 2), (2, 2), (3, 2))
    assert ROTATIONS["I"][3] == ((1, 0), (1, 1), (1, 2), (1, 3))


def test_T_piece_rotation():
    assert ROTATIONS["T"][0] == ((0, 1), (1, 0), (1, 1), (2, 1))
    assert ROTATIONS["T"][1] == ((1, 0), (1, 1), (1, 2), (2, 1))
    assert ROTATIONS["T"][2] == ((0, 1), (1, 1), (1, 2), (2, 1))
    assert ROTATIONS["T"][3] == ((0, 1), (1, 0), (1, 1), (1, 2))


def test_O_piece_never_changes():
    assert all(state == ROTATIONS["O"][0] for state in ROTATIONS["O"])
