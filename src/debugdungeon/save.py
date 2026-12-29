"""Save system: JSON profile in the user's home directory.

Tracks XP, coins, combo, daily streak, per-level state and the Bugdex.
Level status: "fixed" (unassisted) | "assisted" (used reveal) | absent (open).
"""

from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

SAVE_DIR = Path.home() / ".debugdungeon"
SAVE_FILE = SAVE_DIR / "save.json"

_DEFAULT = {
    "version": 1,
    "tutorial_done": False,
    "xp": 0,
    "coins": 0,
    "combo": 0,
    "streak": 0,
    "last_day": "",
    "levels": {},        # id -> {status, attempts, hints_used}
    "bugdex": [],        # monster ids encountered/defeated
    "muted": False,
}


class SaveData:
    def __init__(self, path: Path = SAVE_FILE):
        self.path = path
        self.data = json.loads(json.dumps(_DEFAULT))
        self.load()

    # ---- persistence --------------------------------------------------------
    def load(self) -> None:
        try:
            if self.path.exists():
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update(loaded)
        except (OSError, json.JSONDecodeError):
            pass  # corrupted save: keep defaults, will be rewritten on save()

    def save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, indent=1), encoding="utf-8")
            tmp.replace(self.path)
        except OSError:
            pass

    def reset(self) -> None:
        muted = self.data.get("muted", False)
        self.data = json.loads(json.dumps(_DEFAULT))
        self.data["muted"] = muted
        self.save()

    # ---- convenience accessors ----------------------------------------------
    @property
    def xp(self) -> int:
        return int(self.data["xp"])

    @property
    def coins(self) -> int:
        return int(self.data["coins"])

    @property
    def combo(self) -> int:
        return int(self.data["combo"])

    @property
    def streak(self) -> int:
        return int(self.data["streak"])

    @property
    def player_level(self) -> int:
        return self.xp // 250 + 1

    def level_state(self, level_id: str) -> dict:
        return self.data["levels"].get(level_id, {})

    def is_fixed(self, level_id: str) -> bool:
        return self.level_state(level_id).get("status") in ("fixed", "assisted")

    # ---- progression events ---------------------------------------------------
    def touch_day(self) -> None:
        """Update the daily streak. Called on any level success."""
        today = _dt.date.today().isoformat()
        last = self.data.get("last_day", "")
        if last == today:
            return
        yesterday = (_dt.date.today() - _dt.timedelta(days=1)).isoformat()
        self.data["streak"] = self.streak + 1 if last == yesterday else 1
        self.data["last_day"] = today

    def record_attempt(self, level_id: str) -> int:
        st = self.data["levels"].setdefault(level_id, {"status": "open", "attempts": 0, "hints_used": 0})
        st["attempts"] = st.get("attempts", 0) + 1
        return st["attempts"]

    def record_hint(self, level_id: str) -> None:
        st = self.data["levels"].setdefault(level_id, {"status": "open", "attempts": 0, "hints_used": 0})
        st["hints_used"] = st.get("hints_used", 0) + 1

    def record_success(self, level, assisted: bool) -> dict:
        """Apply rewards. Returns a summary dict for the UI."""
        st = self.data["levels"].setdefault(level.id, {"status": "open", "attempts": 0, "hints_used": 0})
        first_time = st.get("status") not in ("fixed", "assisted")
        st["status"] = "assisted" if assisted else "fixed"

        attempts = max(1, st.get("attempts", 1))
        if not assisted and attempts == 1:
            self.data["combo"] = min(self.combo + 1, 5)
        elif attempts >= 3:
            self.data["combo"] = 0

        mult = 1.0 + 0.15 * self.combo
        xp = int(level.xp * mult)
        coins = level.coins
        if assisted:
            xp, coins = xp // 2, coins // 2
        if not first_time:
            xp, coins = xp // 4, 0  # replays give a trickle

        self.data["xp"] = self.xp + xp
        self.data["coins"] = self.coins + coins
        if level.monster and level.monster not in self.data["bugdex"]:
            self.data["bugdex"].append(level.monster)
        self.touch_day()
        self.save()
        return {"xp": xp, "coins": coins, "combo": self.combo,
                "first_time": first_time, "assisted": assisted}

    def record_failure(self, level_id: str) -> None:
        st = self.level_state(level_id)
        if st.get("attempts", 0) > 0 and st["attempts"] % 3 == 0:
            self.data["combo"] = 0
        self.save()
