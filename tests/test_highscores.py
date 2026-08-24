"""Tests for the persistent high-score store."""

from tetris.highscores import HighScoreStore, TOP_N


def test_record_ranks_and_persists(tmp_path):
    store = HighScoreStore(tmp_path / "hs.json")
    assert store.record(100, 1, 0) == 1
    assert store.record(200, 3, 1) == 1  # better score takes rank 1
    assert store.record(150, 2, 0) == 2
    # a fresh store instance reads the same file
    again = HighScoreStore(tmp_path / "hs.json")
    top = again.load()
    assert [s.score for s in top] == [200, 150, 100]
    assert again.best() == 200


def test_zero_score_is_not_recorded(tmp_path):
    store = HighScoreStore(tmp_path / "hs.json")
    assert store.record(0, 0, 0) is None
    assert store.load() == []


def test_keeps_only_top_n(tmp_path):
    store = HighScoreStore(tmp_path / "hs.json")
    for score in range(1, TOP_N + 2):  # 1..11
        store.record(score, 0, 0)
    top = store.load()
    assert [s.score for s in top] == list(range(TOP_N + 1, 1, -1))


def test_ties_rank_by_older_first(tmp_path):
    store = HighScoreStore(tmp_path / "hs.json")
    store.record(500, 0, 0)
    rank = store.record(500, 0, 0)  # equal score, later date
    assert rank == 2


def test_corrupt_file_falls_back_to_empty(tmp_path):
    path = tmp_path / "hs.json"
    path.write_text("not json {")
    assert HighScoreStore(path).load() == []
    # recording into a corrupt file still works
    assert HighScoreStore(path).record(10, 0, 0) == 1


def test_missing_file_is_empty(tmp_path):
    store = HighScoreStore(tmp_path / "nope" / "hs.json")
    assert store.load() == []
    assert store.best() == 0
