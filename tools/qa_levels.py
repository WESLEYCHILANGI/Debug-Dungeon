#!/usr/bin/env python
"""QA gate: execute every level against the real PHP sandbox.

Rules enforced:
  1. Every non-oracle STARTER must FAIL its tests (the bug must exist).
  2. Every non-oracle SOLUTION must PASS all tests (and produce no warnings
     unless the level is specifically about producing them).
  3. Every ORACLE's declared correct choice must equal the code's real,
     normalized output — and no other choice may equal it.

Run:  python tools/qa_levels.py  [--only z05]
"""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from debugdungeon.content import load_levels  # noqa: E402
from debugdungeon.sandbox import PhpSandbox  # noqa: E402


def norm(s: str) -> str:
    s = s.replace("\r\n", "\n")
    return "\n".join(line.rstrip() for line in s.split("\n")).strip()


# Generous wall-clock backstop: under parallel QA load, process startup can
# be slow. Real infinite loops are still killed by PHP's max_execution_time=3.
TIME_LIMIT = 12.0


def check_level(sb: PhpSandbox, lv) -> list[str]:
    problems: list[str] = []
    if lv.type == "oracle":
        res = sb.run(lv.code, [], time_limit=TIME_LIMIT)
        if not res.ok or res.error:
            problems.append(f"oracle code errored: {res.error}")
            return problems
        actual = norm(res.output)
        if norm(lv.choices[lv.correct]) != actual:
            problems.append(
                f"oracle correct choice != real output.\n"
                f"      declared: {lv.choices[lv.correct]!r}\n"
                f"      actual:   {actual!r}")
        for i, ch in enumerate(lv.choices):
            if i != lv.correct and norm(ch) == actual:
                problems.append(f"oracle distractor #{i + 1} also equals real output")
        return problems

    starter = sb.run(lv.code, lv.tests, time_limit=TIME_LIMIT)
    if starter.passed:
        problems.append("STARTER PASSES — the bug doesn't exist or tests are too weak")
    solution = sb.run(lv.solution, lv.tests, time_limit=TIME_LIMIT)
    if not solution.passed:
        detail = solution.error or [t for t in solution.tests if not t["pass"]][:2]
        problems.append(f"SOLUTION FAILS: {detail}")
    if solution.timed_out:
        problems.append("solution timed out")
    return problems


def main() -> int:
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]

    sb = PhpSandbox()
    if not sb.available:
        print("PHP not found — cannot QA levels.")
        return 2

    levels = load_levels()
    if only:
        levels = [lv for lv in levels if lv.id.startswith(only)]
    print(f"QA: {len(levels)} levels against {sb.php}")

    failures: dict[str, list[str]] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda lv: (lv, check_level(sb, lv)), levels))

    for lv, problems in results:
        if problems:
            failures[lv.id] = problems
            print(f"  FAIL {lv.id}")
            for p in problems:
                print(f"      {p}")
        else:
            print(f"  ok   {lv.id}")

    print()
    if failures:
        print(f"QA FAILED: {len(failures)}/{len(levels)} levels have problems.")
        return 1
    print(f"QA PASSED: all {len(levels)} levels verified "
          f"(starter fails, solution passes, oracles honest).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
