#!/usr/bin/env python
"""Compile level source modules into content/levels/*.json.

Validates the schema, assigns ids, applies XP/coin defaults, and refuses to
write anything if a level is malformed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from levelsrc import ALL_LEVELS  # noqa: E402

OUT_DIR = ROOT / "content" / "levels"

VALID_TYPES = {"bug_hunt", "missing_rune", "oracle", "boss"}
VALID_TESTS = {"output", "output_contains", "output_not_contains", "output_regex",
               "function", "throws", "var", "no_warnings", "no_error",
               "code_contains", "code_not_contains"}
DEFAULT_XP = {"bug_hunt": 40, "missing_rune": 45, "oracle": 35, "boss": 100}
DEFAULT_COINS = {"bug_hunt": 15, "missing_rune": 18, "oracle": 12, "boss": 40}

# Monster ids must exist in the game's Bugdex.
sys.path.insert(0, str(ROOT / "src"))
from debugdungeon.content import MONSTERS, ZONES  # noqa: E402


def slugify(title: str) -> str:
    out = []
    for ch in title.lower():
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != "-":
            out.append("-")
    return "".join(out).strip("-")[:34]


def validate(lv: dict, errors: list[str]) -> None:
    where = f"z{lv.get('zone')}-l{lv.get('order')} ({lv.get('title', '?')})"
    if lv.get("type") not in VALID_TYPES:
        errors.append(f"{where}: bad type {lv.get('type')}")
    if not 1 <= int(lv.get("zone", 0)) <= len(ZONES):
        errors.append(f"{where}: bad zone")
    if lv.get("monster") not in MONSTERS:
        errors.append(f"{where}: unknown monster {lv.get('monster')}")
    for field in ("title", "goal", "brief", "code", "solution"):
        if not isinstance(lv.get(field), str) or not lv[field].strip():
            errors.append(f"{where}: missing/empty {field}")
    if lv.get("type") == "oracle":
        ch = lv.get("choices", [])
        if not isinstance(ch, list) or len(ch) < 2 or len(ch) > 4:
            errors.append(f"{where}: oracle needs 2-4 choices")
        if not 0 <= int(lv.get("correct", -1)) < len(ch):
            errors.append(f"{where}: oracle correct index out of range")
        if len(set(ch)) != len(ch):
            errors.append(f"{where}: oracle has duplicate choices")
    else:
        if not lv.get("tests"):
            errors.append(f"{where}: no tests")
        if not lv.get("hints"):
            errors.append(f"{where}: no hints")
        if lv.get("code") == lv.get("solution"):
            errors.append(f"{where}: starter identical to solution")
    for t in lv.get("tests", []):
        if t.get("type") not in VALID_TESTS:
            errors.append(f"{where}: bad test type {t.get('type')}")
        if "desc" not in t:
            errors.append(f"{where}: test missing desc")
    # editor is 80 columns wide; keep code lines readable
    for field in ("code", "solution"):
        for n, line in enumerate(lv.get(field, "").split("\n"), 1):
            if len(line) > 78:
                errors.append(f"{where}: {field} line {n} is {len(line)} chars (>78)")


def main() -> int:
    errors: list[str] = []
    seen: set[tuple[int, int]] = set()
    for lv in ALL_LEVELS:
        key = (lv["zone"], lv["order"])
        if key in seen:
            errors.append(f"duplicate zone/order {key}")
        seen.add(key)
        validate(lv, errors)

    # zone ordering must be contiguous starting at 1
    by_zone: dict[int, list[int]] = {}
    for lv in ALL_LEVELS:
        by_zone.setdefault(lv["zone"], []).append(lv["order"])
    for z, orders in sorted(by_zone.items()):
        if sorted(orders) != list(range(1, len(orders) + 1)):
            errors.append(f"zone {z}: orders not contiguous: {sorted(orders)}")
    for z in range(1, len(ZONES) + 1):
        if z not in by_zone:
            errors.append(f"zone {z} has no levels")

    if errors:
        print(f"CONTENT VALIDATION FAILED ({len(errors)} errors):")
        for e in errors:
            print("  -", e)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.json"):
        old.unlink()

    for lv in ALL_LEVELS:
        data = {
            "id": f"z{lv['zone']:02d}-l{lv['order']:02d}-{slugify(lv['title'])}",
            "zone": lv["zone"],
            "order": lv["order"],
            "type": lv["type"],
            "title": lv["title"],
            "monster": lv["monster"],
            "goal": lv["goal"],
            "brief": lv["brief"],
            "code": lv["code"],
            "solution": lv["solution"],
            "tests": lv.get("tests", []),
            "hints": lv.get("hints", []),
            "xp": lv.get("xp", DEFAULT_XP[lv["type"]]),
            "coins": lv.get("coins", DEFAULT_COINS[lv["type"]]),
            "choices": lv.get("choices", []),
            "correct": lv.get("correct", -1),
        }
        path = OUT_DIR / f"{data['id']}.json"
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False),
                        encoding="utf-8")

    zones = {z: len(v) for z, v in sorted(by_zone.items())}
    print(f"OK: wrote {len(ALL_LEVELS)} levels to {OUT_DIR}")
    print("   per zone:", zones)
    return 0


if __name__ == "__main__":
    sys.exit(main())
