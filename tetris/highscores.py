"""Persistent top-scores, stored as JSON in the platform user-data dir.

Location:
- Linux:   ~/.local/share/qwen-tetris/highscores.json
- macOS:   ~/Library/Application Support/qwen-tetris/highscores.json
- Windows: %APPDATA%/qwen-tetris/highscores.json
"""

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from platformdirs import user_data_dir

TOP_N = 10
_APP_NAME = "qwen-tetris"


@dataclass(frozen=True)
class HighScore:
    score: int
    lines: int
    level: int
    date: str  # ISO-8601 UTC


class HighScoreStore:
    def __init__(self, path: Path | None = None) -> None:
        if path is None:
            path = Path(user_data_dir(_APP_NAME)) / "highscores.json"
        self.path = path

    def load(self) -> list[HighScore]:
        """Best-first list, up to TOP_N entries.  Never raises."""
        try:
            raw = json.loads(self.path.read_text())
            scores = [
                HighScore(
                    score=int(e["score"]),
                    lines=int(e.get("lines", 0)),
                    level=int(e.get("level", 0)),
                    date=str(e.get("date", "")),
                )
                for e in raw
            ]
        except (OSError, ValueError, TypeError, KeyError):
            return []
        scores.sort(key=lambda s: (-s.score, s.date))
        return scores[:TOP_N]

    def best(self) -> int:
        top = self.load()
        return top[0].score if top else 0

    def record(self, score: int, lines: int, level: int) -> int | None:
        """Store a finished game.  Returns its 1-based rank, or None if it
        did not make the top N (or the score was 0)."""
        if score <= 0:
            return None
        top = self.load()
        entry = HighScore(
            score=score,
            lines=lines,
            level=level,
            date=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )
        top.append(entry)
        top.sort(key=lambda s: (-s.score, s.date))
        top = top[:TOP_N]
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps([asdict(s) for s in top], indent=2) + "\n")
        except OSError:
            return None
        return next((i + 1 for i, s in enumerate(top) if s is entry), None)


def default_store() -> HighScoreStore:
    return HighScoreStore()
