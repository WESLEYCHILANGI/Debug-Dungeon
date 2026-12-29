# DEBUG DUNGEON: The ElePHPant's Quest
## Game Design Blueprint — a 2D game that teaches PHP by fixing broken code

**Team:** Python developers
**Engine:** Python (Pygame-CE / Arcade)
**Target platforms:** Windows, macOS, Linux desktop (MVP), web export later (pygbag)
**Audience:** Absolute beginners → advanced PHP developers
**Version:** 1.0 (2026-07-07)

---

## 1. High Concept

You are **Byte**, a young blue elephant (a nod to the ElePHPant, PHP's mascot) living in
**Serverland** — a once-thriving world powered by PHP scripts. A catastrophic event called
**The Great Parse Error** has corrupted the world's code. Bridges won't render, doors return
`500` errors, NPCs are stuck in infinite loops, and monsters called **Bugs** roam free.

The player restores Serverland zone by zone by doing one core thing:
**finding and fixing errors in real, runnable PHP code.**

Every gate, machine, NPC, and boss in the world is driven by an actual PHP snippet.
Broken snippet = broken world object. Fix the code → the world visibly repairs itself
in real time. That cause-and-effect ("my code fix rebuilt the bridge") is the emotional
hook that makes learning feel like power.

**One-line pitch:** *Zelda-style 2D exploration where your sword is a code editor and every
enemy is a real PHP bug.*

---

## 2. Design Pillars

1. **Real code, real execution.** Never fake it. Every puzzle is genuine PHP executed in a
   sandbox. The player's fix either runs or it doesn't — the game never "pretends" code works.
2. **The world IS the output.** Code results render as world state: an array becomes a row of
   planks in a bridge; an `echo` becomes an NPC speaking; a failed `if` is a locked door.
3. **Errors are enemies, not failures.** Dying to a `TypeError` monster teaches you what a
   TypeError is. Failure states always teach; there is no dead-end failure.
4. **Five-minute loops, fifty-hour arc.** Every play session of 5 minutes produces a visible
   win (a fixed snippet, a repaired tile, a streak day). The full curriculum spans 200+ levels.
5. **Curriculum-true.** Level order follows established free PHP curricula (Section 6), so a
   player who finishes the game has genuinely covered beginner-to-advanced PHP.

---

## 3. Core Gameplay Loop

```
 ┌────────────────────────────────────────────────────────────────┐
 │  EXPLORE (30–90s)                                              │
 │  Walk the 2D zone, find a broken object (flickering red glyph) │
 └──────────────┬─────────────────────────────────────────────────┘
                ▼
 ┌────────────────────────────────────────────────────────────────┐
 │  INSPECT (10s)                                                 │
 │  Interact → "Code Lens" opens: the object's PHP source +       │
 │  its intended behavior ("This bridge should span 7 planks")    │
 └──────────────┬─────────────────────────────────────────────────┘
                ▼
 ┌────────────────────────────────────────────────────────────────┐
 │  DEBUG (1–5 min)  ← the learning happens here                  │
 │  In-game editor with syntax highlighting. Player edits code.   │
 │  RUN button executes in the PHP sandbox. Output/errors shown   │
 │  in a console panel styled as Byte's "Trunk Terminal".         │
 └──────────────┬─────────────────────────────────────────────────┘
                ▼
 ┌────────────────────────────────────────────────────────────────┐
 │  VERIFY (instant)                                              │
 │  Hidden test assertions run against the player's code.         │
 │  Pass → world object animates back to life, XP + loot burst.   │
 │  Fail → error monster spawns / hint meter fills. Try again.    │
 └──────────────┬─────────────────────────────────────────────────┘
                ▼
 ┌────────────────────────────────────────────────────────────────┐
 │  REWARD (10s)                                                  │
 │  XP, coins, combo multiplier, new path opens, story beat.      │
 │  Loop restarts with the next broken object.                    │
 └────────────────────────────────────────────────────────────────┘
```

### 3.1 The three puzzle types (rotated to prevent monotony)

| Type | Name in-game | What the player does | Teaches |
|---|---|---|---|
| **Fix-it** | *Bug Hunt* | Code is broken (syntax/runtime/logic error). Find and fix it. | Debugging, error reading |
| **Fill-in** | *Missing Rune* | Code has `/* ??? */` gaps. Complete it so tests pass. | Writing new constructs |
| **Predict** | *Oracle Trial* | Working code shown; player must predict the output (multiple choice or typed) before it runs. | Code reading, mental execution |

Ratio per zone: ~60% Bug Hunt, 25% Missing Rune, 15% Oracle Trial.
Boss fights combine all three under light time pressure.

### 3.2 Error monsters (enemy design = PHP error taxonomy)

Enemies are literal manifestations of PHP error classes. Fighting them = fixing the
error that spawned them. This makes the PHP error taxonomy memorable.

| Monster | PHP error it embodies | Behavior |
|---|---|---|
| **Parsey** (spiky slime) | `Parse error: syntax error, unexpected ...` | Blocks paths; dies when the missing `;` or `}` is added |
| **Nully** (ghost) | `Undefined variable` / `null` access warnings | Invisible until you `var_dump()` it with the Inspect skill |
| **The Typo Twins** | `Undefined function` (misspelled names) | Mirror-image enemies; spot the one spelled wrong |
| **Loopwyrm** | Infinite loop | A snake chasing its tail; break its loop condition to defeat it |
| **Fatalis** (zone boss) | `Fatal error: Uncaught TypeError/Exception` | Multi-phase boss; each phase is a stack-trace frame you must fix bottom-up |
| **Off-By-Wan** | Off-by-one logic errors | Always stands one tile from where you expect |
| **Deprecat** (vulture) | Deprecation warnings | Doesn't hurt you now, but evolves into Fatalis if ignored for 3 levels |
| **Injektor** (endgame) | SQL injection / XSS | Security-world boss; defeated with prepared statements & `htmlspecialchars()` |

### 3.3 Player abilities (unlocked as skills, mapped to real debugging tools)

| Ability | Unlock zone | Real-world equivalent |
|---|---|---|
| **Trunk Terminal** | Zone 1 | Running `php file.php`, reading output |
| **Dump Vision** (`var_dump` blast) | Zone 2 | `var_dump()` / `print_r()` — reveals invisible values on screen |
| **Error Ear** | Zone 2 | `error_reporting(E_ALL)` — hear/see warnings as whispers before they become monsters |
| **Trace Rope** | Zone 5 | Reading stack traces — a rope that leads from the crash site to the true origin line |
| **Breakpoint Anchor** | Zone 7 | Step debugging (Xdebug concept) — freeze a machine mid-execution and inspect its state |
| **Lint Shield** | Zone 8 | Static analysis — highlights suspicious code before running it |

---

## 4. Addiction & Retention Systems (ethical, learning-aligned)

Every retention mechanic must reward *learning behavior*, never just time-in-app.

### 4.1 Session-level (moment-to-moment dopamine)
- **Combo Meter:** consecutive first-try fixes build a multiplier (×1 → ×5). Broken by
  3 failed runs, not by time — thinking is free, guessing is punished gently.
- **Juice on success:** screen shake, particle burst of green `✓` glyphs, rising chime
  arpeggio, the fixed object visibly rebuilding tile-by-tile. Success must *feel* physical.
- **Near-miss feedback:** if tests are 3/4 passing, show "SO CLOSE — 1 assertion left"
  with the failing assertion named. Near-misses are the strongest retry driver.
- **Instant restart:** zero friction between attempts. RUN is one keypress (Ctrl+Enter).

### 4.2 Day-level (come back tomorrow)
- **Streak Flame:** daily streak shown on Byte's lantern. Protected by one free
  "Streak Freeze" earned per 10 levels (Duolingo-proven mechanic).
- **Daily Bug Bounty:** one procedurally-selected review level from *previously learned*
  material (spaced repetition in disguise). Pays double coins.
- **Rest bonus:** first 3 levels each day give +50% XP — rewards showing up, caps grinding.

### 4.3 Week/month-level (long arc)
- **Zone map as progress artifact:** the world map visibly heals — grey corrupted static
  becomes lush pixel art as zones complete. Screenshot-shareable.
- **Certification Gates:** end of each Act = a "Recompile Exam" (10-level gauntlet, no hints).
  Passing awards a shareable badge ("PHP Apprentice", "Function Wizard", "OOP Architect",
  "Security Sentinel", "PHP Pro").
- **Collection meta-game:** defeated monster types fill a **Bugdex** with the real PHP docs
  entry for each error. Completionists literally collect the PHP manual.
- **Sandbox Workshop (endgame unlock):** a free-build zone where players script their own
  world machines in PHP — user-generated levels shareable as JSON.

### 4.4 Difficulty & flow protection
- **Adaptive hint ladder** (see 5.3): stuck players get progressively concrete hints; the
  game never hard-blocks progress for more than ~4 minutes of failure.
- **Dynamic review injection:** 3 failures on a concept → the game quietly schedules 2 easier
  refresher levels on that concept into the next session.
- **Skip token:** 1 per zone. Skipped levels return in the Daily Bug Bounty pool.

---

## 5. The Learning Engine

### 5.1 Concept graph
Every level tags 1–3 concepts (e.g., `arrays.indexing`, `loops.foreach`, `oop.inheritance`).
A directed prerequisite graph gates level unlocks:

```
variables → types → operators → conditionals → loops → arrays
    → functions → scope → strings-advanced → superglobals/forms
    → oop.classes → oop.inheritance → oop.interfaces → exceptions
    → files → composer/namespaces → pdo/databases → security
    → sessions/cookies → apis/json → testing → patterns → framework-lite
```

The player's **mastery score** per concept (0–100) updates on every attempt:
first-try pass +big, pass-with-hints +small, Oracle Trial correct +medium,
review-level pass +decay-reset. Below-threshold mastery triggers review injection.

### 5.2 Test-driven verification
Each level ships hidden assertions (PHPUnit-style, run in the sandbox):

- Output assertions: `assertOutputEquals("Hello, Serverland!")`
- Return assertions: `assertSame(28, repair_bridge([3,7,18]))`
- Behavior assertions: `assertNoWarnings()`, `assertThrows(TypeError::class)`
- Anti-cheat assertions: forbid trivial hardcoding (e.g., solution must still pass with a
  second randomized input set the player never sees).

### 5.3 Hint ladder (4 rungs, each costs a little combo, never coins)
1. **Nudge** — restates the goal + names the general concept ("Something about the loop's
   stopping condition…").
2. **Locate** — highlights the offending line range.
3. **Explain** — mini-lesson card: the rule being violated, with a *different* example
   (sourced from curriculum material, see §6).
4. **Reveal** — shows the fix with a line-by-line explanation, marks the level "assisted"
   (it re-enters the review pool; full XP only on unassisted re-clear).

### 5.4 Micro-lessons ("Scroll of Knowledge")
Before each *new* concept, a skippable 3–5 panel comic-style lesson: one screen of prose max,
one annotated code example, one "you try it" warm-up. Written by adapting free curriculum
sources (§6). Lessons are re-readable anytime from the Bugdex/Library.

---

## 6. Curriculum: 5 Acts, 12 Zones, ~220 Levels

Content is adapted from established free/open learning material so coverage is credible:

| Source | Used for | License note |
|---|---|---|
| **php.net manual + official tutorial** | Ground truth for all lessons, Bugdex entries | Free to reference; paraphrase, link out |
| **PHP The Right Way** (phptherightway.com) | Modern practice: Composer, PSR, security, deployment | CC BY-NC-SA — paraphrase + attribute |
| **W3Schools PHP tutorial** | Beginner sequencing (Act I ordering) | Sequence inspiration only, original content |
| **PHP Apprentice** (phpapprentice.com) | Intermediate chapters (OOP, Composer) — open source book | CC licensed |
| **Exercism PHP track** | Exercise design patterns & test-first style | MIT-licensed exercises, attribute |
| **Laracasts "PHP for Beginners"** (free series) | Project-arc inspiration for Act IV | Inspiration only |
| **OWASP PHP guidance** | Act V security zone | Open documentation |

> Legal rule for the team: we adapt *concept order and pedagogy*; all in-game prose, code
> snippets, and puzzles are written by us. Attribute inspirations in credits + Library links.

### ACT I — THE SHATTERED VILLAGE (Beginner) · Zones 1–3 · ~55 levels

**Zone 1: Echo Meadows** (12 levels) — *"Make the world speak again."*
`<?php` tags, `echo`/`print`, strings & quoting, comments, semicolons, basic `Parse error` reading.
- Sample Bug Hunt (Level 1-03): the village sign is blank.
  ```php
  <?php
  echo "Welcome to Echo Meadows!'   // ← mismatched quotes + missing ;
  ```
- Boss: **Parsey Prime** — a 10-line script with 3 stacked syntax errors; each fix removes a shield.

**Zone 2: Variable Valley** (18 levels) — *"Name things, and they become real."*
Variables, types (int/float/string/bool/null), type juggling & `==` vs `===`, constants,
arithmetic/string operators, `var_dump` (unlocks **Dump Vision**).
- Sample: a shopkeeper NPC charges wrong prices because `"5" + "5 apples"` — teach coercion.
- Boss: **Nully** — invisible ghost; use Dump Vision on 4 pedestals to reveal which variable
  was never initialized.

**Zone 3: Fork Road & Loopwood** (25 levels) — *"Choose, and repeat."*
`if/elseif/else`, `switch`/`match`, ternary, `while`, `do-while`, `for`, `foreach` (preview),
`break`/`continue`, nested loops.
- Sample (bridge builder):
  ```php
  <?php
  // The bridge needs exactly 7 planks. It currently never stops building...
  $planks = 0;
  while ($planks <= 7) {      // off-by-one: builds 8, bridge collapses
      build_plank();
      // missing $planks++;  ← also an infinite loop until added
  }
  ```
- Boss: **Loopwyrm** — three loop chambers (infinite `while`, wrong `for` bounds, misplaced
  `break`); fix all three while the wyrm circles faster.
- 🎓 **Recompile Exam → badge: PHP APPRENTICE**

### ACT II — THE FUNCTION FOUNDRY (Late-beginner) · Zones 4–5 · ~45 levels

**Zone 4: Array Archipelago** (22 levels)
Indexed/associative/multidimensional arrays, `count`, `array_push/pop/merge/keys/values`,
`sort` family, `in_array`/`array_search`, `foreach` mastery, array destructuring, `list()`.
- Island chain where each island is an array; bridges between them are built by array functions.
- Boss: **The Shuffler** — restores a scrambled inventory using the right sort + key ops.

**Zone 5: The Function Foundry** (23 levels)
Defining functions, parameters/defaults, return values, type declarations & return types,
scope & `global` (and why to avoid it), variadics, anonymous functions/closures, arrow fns,
callables, `array_map/filter/reduce`. Unlocks **Trace Rope** (stack trace reading).
- Boss: **Fatalis (first encounter)** — a 4-frame stack trace; player follows the Trace Rope
  from the crash line up through 3 function calls to fix the true origin.
- 🎓 **Recompile Exam → badge: FUNCTION WIZARD**

### ACT III — THE OBJECT OBSERVATORY (Intermediate) · Zones 6–7 · ~45 levels

**Zone 6: Class Citadel** (25 levels)
Classes/objects, properties/methods, `$this`, constructors/promotion, visibility,
static, inheritance, `abstract`, interfaces, traits, `instanceof`, late static binding (light).
- The Citadel's golems are objects; the player edits their class blueprints. Fixing a parent
  class visibly repairs *all* golems inheriting from it — inheritance made tangible.
- Boss: **The Diamond Golem** — conflicting trait methods; resolve with `insteadof`/`as`.

**Zone 7: Exception Peaks** (20 levels)
Errors vs exceptions, `try/catch/finally`, custom exceptions, exception hierarchy, `throw`,
error handlers, strictness (`declare(strict_types=1)`). Unlocks **Breakpoint Anchor**.
- Mountain weather = uncaught exceptions; catching them at the right altitude (call level)
  clears storms. Catch too broadly (Pokémon `catch (\Throwable)`) → fog hides treasure (teaches
  precise catching).
- 🎓 **Recompile Exam → badge: OOP ARCHITECT**

### ACT IV — THE DATA DEPTHS (Upper-intermediate) · Zones 8–10 · ~50 levels

**Zone 8: Composer's Conservatory** (12 levels)
Namespaces, `use`, autoloading, Composer & `composer.json`, PSR-4/PSR-12, semantic versioning.
Unlocks **Lint Shield**. (Sandbox ships a faux-Composer with an offline package registry of
in-game "instrument" packages.)

**Zone 9: The Data Depths** (22 levels)
File I/O, JSON encode/decode, superglobals (`$_GET/$_POST/$_SERVER`), form handling,
validation & `filter_var`, sessions & cookies, then **PDO**: connections, prepared statements,
transactions (against an embedded SQLite DB styled as the "Memory Coral").
- Boss: **The Corruptor** — a transaction that half-completes; wrap it correctly or the coral
  bank loses villagers' savings.

**Zone 10: Firewall Fortress** (16 levels) — *Security*
SQL injection, XSS, CSRF tokens, password hashing (`password_hash`/`verify`), file upload
safety, `htmlspecialchars`, input validation philosophy. Based on OWASP guidance.
- Boss: **Injektor** — attacks the fortress gate with `' OR 1=1 --`; the player rewrites the
  gate's query as a prepared statement, then patches an XSS hole in the guest book.
- 🎓 **Recompile Exam → badge: SECURITY SENTINEL**

### ACT V — THE PRO SUMMIT (Advanced) · Zones 11–12 · ~30 levels + endgame

**Zone 11: The Testing Grounds**
PHPUnit basics, arrange-act-assert, mocking (light), TDD flow (player *writes the tests* that
expose a hidden bug in an NPC's machine — role reversal), generators & iterators, enums,
readonly properties, first-class callable syntax, `match` mastery, null-safe operator.

**Zone 12: Summit of Patterns**
Dependency injection, factory/strategy/observer (each pattern is a summit shrine machine),
MVC-in-miniature: the final quest assembles a tiny working web app (router → controller →
model → view) from parts fixed throughout the game, served by PHP's built-in dev server —
the game literally opens `localhost:8080` in a browser as the finale.
- Final boss: **The Great Parse Error itself** — a legacy 150-line spaghetti file. Refactor
  it (extract functions, add types, fix injections, add tests) under a "code health" meter.
- 🎓 **Final exam → badge: PHP PRO** + Sandbox Workshop unlock + New Game+ (levels replay
  with stricter constraints: `strict_types`, no hints, par attempt counts).

---

## 7. Technical Architecture (Python)

```
┌──────────────────────────────────────────────────────────────────┐
│                        GAME CLIENT (Python)                      │
│                                                                  │
│  ┌──────────────┐  ┌───────────────┐  ┌───────────────────────┐  │
│  │ Pygame-CE    │  │ Code Editor   │  │ UI Layer (pygame-gui) │  │
│  │ world render │  │ widget        │  │ dialogs, HUD, Bugdex  │  │
│  │ ECS entities │  │ (Pygments     │  │                       │  │
│  │ tilemaps     │  │  highlighting)│  │                       │  │
│  └──────┬───────┘  └──────┬────────┘  └──────────┬────────────┘  │
│         └─────────────────┼──────────────────────┘               │
│                  ┌────────▼────────┐                             │
│                  │  Game Core      │  state machine, save system,│
│                  │  (pure Python)  │  mastery model, hint ladder │
│                  └────────┬────────┘                             │
└───────────────────────────┼──────────────────────────────────────┘
                            │ JSON over subprocess pipe
                  ┌─────────▼─────────┐
                  │  PHP SANDBOX      │  bundled portable php-cli
                  │  runner.py        │  • per-run process, 2s CPU │
                  │                   │    timeout, memory limit   │
                  │                   │  • disabled functions:     │
                  │                   │    exec, shell_exec, popen,│
                  │                   │    proc_open, curl, fopen  │
                  │                   │    (URL wrappers off)      │
                  │                   │  • open_basedir jail       │
                  │                   │  • captures stdout/stderr, │
                  │                   │    exit code, warnings     │
                  │                   │  • runs hidden assertions  │
                  └───────────────────┘
```

### 7.1 Key decisions
- **Engine: Pygame-CE** (or Python Arcade). Pure-Python team, 2D tile-based needs, huge
  ecosystem, easy juice (particles/tweens via `pytweening`). Godot rejected (not Python-team
  native); web build later via **pygbag** (with a server-side execution API replacing the
  local sandbox — see 7.4).
- **PHP execution: bundled portable PHP CLI** (php.exe / php binary shipped in `vendor/php/`
  per platform, ~30 MB). Zero install friction — the #1 dropout risk for beginners is
  environment setup; we eliminate it entirely.
- **Sandboxing:** every run = fresh subprocess with `-d` INI overrides:
  `max_execution_time=2`, `memory_limit=64M`, `disable_functions=<network/exec list>`,
  `open_basedir=<scratch dir>`. Infinite loops are killed by the Python side
  (`process.wait(timeout=3)` → the *game* narrates it: "Loopwyrm has trapped this machine!").
- **Editor widget:** custom Pygame text widget with **Pygments** for PHP syntax highlighting,
  line numbers, error-line gutter markers, Ctrl+Enter to run. (Fallback plan: embed a minimal
  editor first — highlighting can ship in milestone 2.)
- **Data-driven levels:** all content is JSON + PHP snippet files; zero levels hardcoded.
  Enables the level editor, community content, and non-programmer content authoring.
- **Persistence:** SQLite save file (profile, mastery scores, streaks, Bugdex, level stats).

### 7.2 Level file format
```json
{
  "id": "z03-l07-bridge-builder",
  "zone": 3,
  "type": "bug_hunt",
  "concepts": ["loops.while", "operators.increment"],
  "title": "The Unending Bridge",
  "world_object": "bridge_east",
  "goal_text": "The bridge must have exactly 7 planks.",
  "starter_code": "levels/z03/l07/starter.php",
  "solution_code": "levels/z03/l07/solution.php",
  "tests": [
    {"call": "count_planks()", "assert": "same", "expected": 7},
    {"assert": "max_runtime_ms", "expected": 1500},
    {"assert": "no_warnings"}
  ],
  "randomized_inputs": [{"planks_needed": [5, 9, 12]}],
  "hints": [
    "The bridge keeps building past its end. When should the loop stop?",
    "Look at line 4 — how many times does this loop actually run? Count carefully.",
    {"lesson": "loops.off_by_one"},
    {"reveal": true}
  ],
  "rewards": {"xp": 40, "coins": 15, "bugdex": "loopwyrm_lesser"},
  "par_attempts": 2
}
```

### 7.3 Repo layout
```
codegame/
├─ BLUEPRINT.md              ← this document
├─ pyproject.toml
├─ src/debugdungeon/
│  ├─ main.py                # entry, scene manager
│  ├─ core/                  # game state, save, mastery model, hint ladder
│  ├─ world/                 # ECS, tilemap loader (Tiled .tmx), entities, monsters
│  ├─ editor/                # code editor widget, console panel
│  ├─ sandbox/               # runner.py, assertion engine, php ini profiles
│  ├─ ui/                    # HUD, dialogs, Bugdex, map screen
│  └─ audio/
├─ content/
│  ├─ levels/z01..z12/       # level JSON + starter/solution PHP
│  ├─ lessons/               # micro-lesson panels (markdown + images)
│  ├─ maps/                  # Tiled maps per zone
│  └─ bugdex/                # monster entries + php.net links
├─ vendor/php/{win,mac,linux}/   # portable PHP binaries
├─ assets/{sprites,tiles,sfx,music,fonts}/
└─ tests/                    # pytest for engine; PHP solution self-tests in CI
```

### 7.4 Web/mobile future path
Local subprocess sandboxing doesn't exist in the browser. Plan: a small **execution API**
(FastAPI + Docker-isolated php-cli pods, 1 req = 1 ephemeral container, same assertion
engine) so the pygbag web build POSTs code and receives the identical result JSON. Same
level format, same client logic — only `sandbox/` swaps implementations behind an interface.

### 7.5 Content pipeline & QA
- Every level's `solution.php` must pass its own tests in CI (pytest spawns the sandbox).
- Every level's `starter.php` must **fail** its tests in CI (guarantees the bug exists).
- A fuzz pass runs solutions against `randomized_inputs` to catch hardcoding loopholes.
- Playtest telemetry (local, opt-in): attempts-per-level and hint usage feed difficulty tuning.

---

## 8. Art, Audio & Feel

- **Style:** 16-bit pixel art, warm palette for healed zones, glitchy desaturated
  corruption shader (palette swap + static noise) for broken zones. Byte the elephant is
  round, blue, expressive — merch-able.
- **The healing gradient is the art direction:** every zone exists in two palettes; fixed
  objects flip tiles from corrupt→healed with a ripple animation. Progress is *visible on
  every screen*.
- **Audio:** each zone's music gains an instrument layer per boss defeated (starts as a
  lonely melody, ends as a full chiptune arrangement — the world audibly heals too).
- **Console voice:** the Trunk Terminal reprints real PHP errors verbatim *plus* Byte's
  plain-language gloss underneath ("`unexpected end of file` — PHP got to the end and was
  still waiting for something. A closing `}` maybe?"). Real error literacy is a core outcome.

---

## 9. Roadmap & Milestones

| Milestone | Scope | Duration | Exit criteria |
|---|---|---|---|
| **M0 – Spike** | Sandbox runner + assertion engine + 1 hardcoded level in a bare Pygame window | 2 wks | Player fixes real PHP, sees pass/fail |
| **M1 – Vertical Slice** | Zone 1 complete: tilemap, movement, Code Lens, editor w/ highlighting, hint ladder, Parsey boss, save file | 6 wks | A stranger completes Zone 1 unaided; >70% finish rate in playtest |
| **M2 – Act I** | Zones 1–3, combo/streak/XP, Bugdex, first exam badge, music/SFX pass | 8 wks | 55 levels CI-green; D1 retention >40% in playtest group |
| **M3 – Early Access** | Acts I–III, adaptive review, Steam/itch build, telemetry | 12 wks | 145 levels; crash-free rate >99% |
| **M4 – 1.0** | Acts IV–V, final boss, New Game+, Sandbox Workshop | 12 wks | Full curriculum; external PHP dev review of content accuracy |
| **M5 – Post-launch** | Web build + execution API, community level sharing, localization | ongoing | — |

**Team shape (5 devs):** 2 × gameplay/engine (Pygame), 1 × sandbox/backend/CI,
1 × content engineer (levels + PHP accuracy, ideally knows PHP well), 1 × tech-art/UI.
Contract: pixel artist + chiptune composer.

**Top risks & mitigations**
1. *Editor UX in Pygame is clunky* → prototype the editor widget in M0; fallback is a
   side-docked native window (pygame + tkinter hybrid) if the custom widget fights us.
2. *Curriculum accuracy* → recruit 2 experienced PHP devs as content reviewers from M2.
3. *"Educational game" stigma* → market as a puzzle-adventure first (screenshots lead with
   monsters and the healing world, not the editor).
4. *Sandbox escape* → defense in depth (disable_functions + open_basedir + no network + CI
   security tests); web version isolates in throwaway containers anyway.

---

## 10. Success Metrics

| Metric | Target |
|---|---|
| Zone 1 completion (activation) | ≥ 70% of new players |
| D7 retention | ≥ 25% |
| Median session length | 15–25 min (healthy, not exploitative) |
| Hint-free solve rate (tuning signal) | 55–70% per level |
| Curriculum outcome | Act III graduates can pass a standard PHP junior screening quiz |
| Streak health | ≥ 30% of WAU hold a 7-day streak |

---

*"Every bug you fix makes the world a little brighter." — Byte*
