"""Persistent JSON storage for GUESSIFY game history and activity."""

from datetime import datetime
import json
from pathlib import Path
from typing import Any


DEFAULT_HISTORY_PATH = Path(__file__).resolve().parent.parent / "data" / "game_history.json"


class HistoryManager:
    """Manages persistent game history and dashboard statistics."""

    def __init__(self, history_path: Path | str = DEFAULT_HISTORY_PATH) -> None:
        self.history_path = Path(history_path)
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        """Load history from JSON, returning a clean structure on missing/corrupt files."""
        default_payload: dict[str, Any] = {"games": [], "files_analyzed": 0, "recent_activity": []}
        if not self.history_path.exists():
            return default_payload

        try:
            raw = json.loads(self.history_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return default_payload

        if isinstance(raw, list):
            # Support legacy list format gracefully
            return {"games": raw, "files_analyzed": 0, "recent_activity": []}
        if isinstance(raw, dict):
            raw.setdefault("games", [])
            raw.setdefault("files_analyzed", 0)
            raw.setdefault("recent_activity", [])
            return raw
        return default_payload

    def _save(self) -> None:
        """Persist current history data to JSON."""
        self.history_path.write_text(
            json.dumps(self._data, indent=2),
            encoding="utf-8",
        )

    def add_game(self, difficulty: str, attempts: int, score: int, won: bool) -> dict[str, Any]:
        """Record a completed game session."""
        games = self._data["games"]
        entry = {
            "game_number": len(games) + 1,
            "difficulty": difficulty,
            "attempts": attempts,
            "score": score,
            "result": "Won" if won else "Lost",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        games.append(entry)
        self._add_activity(
            f"Number Game ({difficulty}) - {entry['result']} | Score: {score} ({attempts} attempts)"
        )
        self._save()
        return entry

    def record_analysis(self, source_name: str, total_words: int) -> None:
        """Increment analyzed file count and log recent activity."""
        self._data["files_analyzed"] = int(self._data.get("files_analyzed", 0)) + 1
        self._add_activity(f"Word Analyzer - {source_name} ({total_words} words)")
        self._save()

    def _add_activity(self, description: str) -> None:
        """Prepend an activity item, keeping the latest 15 entries."""
        activity = self._data.setdefault("recent_activity", [])
        activity.insert(
            0,
            {
                "description": description,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            },
        )
        self._data["recent_activity"] = activity[:15]

    def get_games(self) -> list[dict[str, Any]]:
        """Return all recorded games, newest first."""
        return list(reversed(self._data.get("games", [])))

    def get_recent_activity(self, limit: int = 6) -> list[dict[str, str]]:
        """Return recent activity items."""
        return self._data.get("recent_activity", [])[:limit]

    def get_stats(self) -> dict[str, int]:
        """Return summary statistics for the Dashboard."""
        games = self._data.get("games", [])
        games_played = len(games)
        games_won = sum(1 for g in games if g.get("result") == "Won")
        best_score = max((int(g.get("score", 0)) for g in games), default=0)
        files_analyzed = int(self._data.get("files_analyzed", 0))
        return {
            "games_played": games_played,
            "games_won": games_won,
            "best_score": best_score,
            "files_analyzed": files_analyzed,
        }

    def clear_history(self) -> None:
        """Clear all recorded games and recent activity."""
        self._data = {"games": [], "files_analyzed": 0, "recent_activity": []}
        self._save()
