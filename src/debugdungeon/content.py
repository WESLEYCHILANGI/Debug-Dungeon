"""Content loader: zones metadata + level JSON files from content/levels/."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path


def _levels_dir() -> Path:
    """Find content/levels/ whether running from source or a frozen bundle."""
    # PyInstaller extracts bundled data under sys._MEIPASS
    meipass = getattr(sys, "_MEIPASS", None)
    candidates = []
    if meipass:
        candidates.append(Path(meipass) / "content" / "levels")
        candidates.append(Path(sys.executable).parent / "content" / "levels")
    candidates.append(Path(__file__).resolve().parents[2] / "content" / "levels")
    for c in candidates:
        if c.exists():
            return c
    return candidates[0]


LEVELS_DIR = _levels_dir()


@dataclass
class Zone:
    num: int
    act: int
    act_name: str
    name: str
    tagline: str
    concepts: str


ZONES: list[Zone] = [
    Zone(1,  1, "ACT I — The Shattered Village",  "Echo Meadows",            "Make the world speak again.",        "echo, strings, semicolons, comments"),
    Zone(2,  1, "ACT I — The Shattered Village",  "Variable Valley",         "Name things, and they become real.", "variables, types, == vs ===, constants"),
    Zone(3,  1, "ACT I — The Shattered Village",  "Fork Road & Loopwood",    "Choose, and repeat.",                "if/else, match, while, for, break"),
    Zone(4,  2, "ACT II — The Function Foundry",  "Array Archipelago",       "Many values, one name.",             "arrays, foreach, sort, search"),
    Zone(5,  2, "ACT II — The Function Foundry",  "The Function Foundry",    "Forge reusable spells.",             "functions, scope, closures, map/filter"),
    Zone(6,  3, "ACT III — The Object Observatory","Class Citadel",          "Blueprints for golems.",             "classes, inheritance, interfaces, traits"),
    Zone(7,  3, "ACT III — The Object Observatory","Exception Peaks",        "Catch the storm.",                   "try/catch, throw, custom exceptions"),
    Zone(8,  4, "ACT IV — The Data Depths",       "Composer's Conservatory", "Order from chaos.",                  "namespaces, use, autoloading"),
    Zone(9,  4, "ACT IV — The Data Depths",       "The Data Depths",         "Memory of the world.",               "JSON, files, forms, PDO & SQL"),
    Zone(10, 4, "ACT IV — The Data Depths",       "Firewall Fortress",       "Hold the gate.",                     "injection, XSS, hashing, validation"),
    Zone(11, 5, "ACT V — The Pro Summit",         "The Testing Grounds",     "Prove it works.",                    "assertions, generators, enums, match"),
    Zone(12, 5, "ACT V — The Pro Summit",         "Summit of Patterns",      "The shape of great code.",           "DI, factory, strategy, MVC, refactoring"),
]

ACT_BADGES = {
    1: "PHP APPRENTICE",
    2: "FUNCTION WIZARD",
    3: "OOP ARCHITECT",
    4: "SECURITY SENTINEL",
    5: "PHP PRO",
}

# Monster catalogue for the Bugdex.
MONSTERS: dict[str, dict] = {
    "parsey":     {"name": "Parsey",           "family": "slime",   "error": "Parse error / syntax error",
                   "lore": "A spiky slime born from missing semicolons and unmatched quotes. PHP stops reading the moment it meets one."},
    "nully":      {"name": "Nully",            "family": "ghost",   "error": "Undefined variable / null",
                   "lore": "A ghost that haunts variables nobody ever assigned. Invisible until you var_dump() it."},
    "typo_twins": {"name": "The Typo Twins",   "family": "twins",   "error": "Undefined function (misspelling)",
                   "lore": "Two identical imps — except one letter. Call the wrong twin and PHP has no idea who you mean."},
    "loopwyrm":   {"name": "Loopwyrm",         "family": "wyrm",    "error": "Infinite loop",
                   "lore": "A serpent chasing its own tail. If a loop's condition never becomes false, the wyrm never lets go."},
    "off_by_wan": {"name": "Off-By-Wan",       "family": "imp",     "error": "Off-by-one logic error",
                   "lore": "Always exactly one tile from where you expect. <= when you meant <, or a count started at 1 instead of 0."},
    "fatalis":    {"name": "Fatalis",          "family": "boss",    "error": "Fatal error / uncaught exception",
                   "lore": "The crash itself. Read its stack trace from the bottom up — the top frame is where it struck, not always where it was born."},
    "shuffler":   {"name": "The Shuffler",     "family": "imp",     "error": "Scrambled data",
                   "lore": "Delights in disordering arrays. Defeated by the right sort() at the right moment."},
    "deprecat":   {"name": "Deprecat",         "family": "vulture", "error": "Deprecation warning",
                   "lore": "Harmless today, fatal tomorrow. Ignore its circling at your peril."},
    "diamond_golem": {"name": "Diamond Golem", "family": "golem",   "error": "Trait method collision",
                   "lore": "Two traits, one method name, zero decisions made. Resolve the conflict with insteadof."},
    "stormcaller": {"name": "Stormcaller",     "family": "boss",    "error": "Uncaught exception",
                   "lore": "Every uncaught exception in Exception Peaks becomes weather. Catch it at the right altitude."},
    "corruptor":  {"name": "The Corruptor",    "family": "boss",    "error": "Half-finished transaction",
                   "lore": "Loves a transfer that debits one account and never credits the other. Slain by transactions."},
    "injektor":   {"name": "Injektor",         "family": "boss",    "error": "SQL injection / XSS",
                   "lore": "Whispers ' OR 1=1 -- at your gates. Prepared statements are the only walls it cannot pass."},
    "parse_error_prime": {"name": "The Great Parse Error", "family": "boss", "error": "Legacy spaghetti",
                   "lore": "The catastrophe that broke Serverland. A 60-line legacy script of stacked bugs. Refactor it and the world is whole."},
}


@dataclass
class Level:
    id: str
    zone: int
    order: int
    type: str            # bug_hunt | missing_rune | oracle | boss
    title: str
    monster: str
    goal: str
    brief: str           # micro-lesson text shown in the goal panel
    code: str            # starter code (broken / incomplete)
    solution: str
    tests: list = field(default_factory=list)
    hints: list = field(default_factory=list)
    xp: int = 40
    coins: int = 15
    choices: list = field(default_factory=list)   # oracle only
    correct: int = -1                              # oracle only

    @property
    def is_boss(self) -> bool:
        return self.type == "boss"


_cache: list[Level] | None = None


def load_levels() -> list[Level]:
    global _cache
    if _cache is not None:
        return _cache
    levels: list[Level] = []
    if LEVELS_DIR.exists():
        for path in sorted(LEVELS_DIR.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            levels.append(Level(**data))
    levels.sort(key=lambda lv: (lv.zone, lv.order))
    _cache = levels
    return levels


def zone_levels(zone: int) -> list[Level]:
    return [lv for lv in load_levels() if lv.zone == zone]


def get_level(level_id: str) -> Level | None:
    for lv in load_levels():
        if lv.id == level_id:
            return lv
    return None


def zone_progress(zone: int, save) -> tuple[int, int]:
    lvls = zone_levels(zone)
    fixed = sum(1 for lv in lvls if save.is_fixed(lv.id))
    return fixed, len(lvls)


def zone_unlocked(zone: int, save) -> bool:
    if zone <= 1:
        return True
    fixed, total = zone_progress(zone - 1, save)
    return total > 0 and fixed >= total


def badges_earned(save) -> list[str]:
    out = []
    for act in range(1, 6):
        zones = [z for z in ZONES if z.act == act]
        if all(zone_progress(z.num, save)[0] == zone_progress(z.num, save)[1]
               and zone_progress(z.num, save)[1] > 0 for z in zones):
            out.append(ACT_BADGES[act])
    return out
