# Debug Dungeon: The ElePHPant's Quest

A 2D adventure game that teaches **PHP from scratch** — by making you fix real,
broken PHP code. Every object in the world is driven by an actual PHP snippet
executed in a locked-down sandbox. Fix the code, and the world heals.

Built in Python (pygame-ce) from [BLUEPRINT.md](BLUEPRINT.md).

## Requirements

- **Python 3.10+** with `pygame-ce` (`pip install -r requirements.txt`)
- **PHP 8.1+** on your PATH (`php -v` must work) — the game runs your code
  through the real PHP interpreter. Set the `DD_PHP` env var to point at a
  specific binary if needed.

## Play

```
python run_game.py
```

First launch starts a guided tutorial in Zone 1. Progress is saved to
`~/.debugdungeon/save.json`.

### Controls

| Where | Key | Action |
|---|---|---|
| World | WASD / Arrows | Move Byte |
| World | E | Inspect broken object / enter portal |
| World | Esc | World map |
| Editor | click / arrows | Move cursor |
| Editor | **Ctrl+Enter** (or F5) | RUN the code |
| Editor | **Ctrl+H** | Hint (4-rung ladder, last rung reveals) |
| Editor | Ctrl+Z / Ctrl+R | Undo / reset to broken state |
| Editor | Esc | Back to world |
| Oracle | 1–4 | Choose the predicted output |
| Map | B | Bugdex (field guide of PHP errors) |
| Anywhere | M | Mute |
| Anywhere | F11 | Fullscreen toggle |

The window is freely resizable: the game renders at a logical 1280×720 and
scales (letterboxed, aspect-correct) to any window or monitor size.

## What's inside

- **96 levels** across **12 zones / 5 acts**, from `echo "hello"` to prepared
  statements, transactions, XSS/CSRF defense, generators, enums, DI, factory,
  observer, MVC and a final legacy-refactor boss.
- **3 puzzle types**: Bug Hunt (fix the error), Missing Rune (write the gap),
  Oracle Trial (predict the output — then it runs for real).
- **Error monsters**: each PHP error class is a creature (Parsey the parse
  error, Nully the undefined variable, Loopwyrm the infinite loop, Injektor
  the SQL injection…) collected into a Bugdex.
- **Progression**: XP, coins, combo multiplier for first-try fixes, daily
  streak, per-act badges, sequential zone unlocks, healing world tiles.
- **Real sandbox**: per-run PHP process with `open_basedir` jail, disabled
  exec/network functions, 64 MB memory cap and a 3-second execution limit —
  infinite loops come back as a friendly Loopwyrm message.

## Project layout

```
run_game.py               launcher
src/debugdungeon/         engine (scenes, sandbox, save, sprites, tutorial)
content/levels/*.json     compiled level data (generated — do not hand-edit)
tools/levelsrc/act*.py    level SOURCE (edit these)
tools/build_content.py    compile levels -> content/levels/
tools/qa_levels.py        run every starter+solution through real PHP
tests/                    pytest suite (engine + end-to-end gameplay)
```

## Content workflow

1. Edit / add levels in `tools/levelsrc/act*.py`
2. `python tools/build_content.py` — schema validation + JSON output
3. `python tools/qa_levels.py` — every starter must FAIL, every solution must
   PASS, every oracle answer must match PHP's real output
4. `python -m pytest tests -q`

## Curriculum sources

Concept order adapted from the php.net manual & official tutorial,
*PHP The Right Way*, *PHP Apprentice*, W3Schools' beginner sequencing,
Exercism's PHP track exercise style, and OWASP guidance for the security zone.
All in-game prose, code and puzzles are original.
