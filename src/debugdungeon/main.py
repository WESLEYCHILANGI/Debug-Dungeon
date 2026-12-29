"""Debug Dungeon entry point: window, scene stack, main loop.

Run with:  python run_game.py   (from the project root)
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import pygame

from .audio import Audio
from .constants import FPS, HEIGHT, WIDTH
from .content import load_levels
from .sandbox import PhpSandbox
from .save import SaveData
from .tutorial import Tutorial


class Game:
    """Shared context + scene stack."""

    def __init__(self, screen):
        self.screen = screen
        self.save = SaveData()
        self.sandbox = PhpSandbox()
        self.audio = Audio(muted=self.save.data.get("muted", False))
        self.tutorial = Tutorial(self)
        self.stack: list = []
        self.running = True

    # ---- scene stack ---------------------------------------------------------
    @property
    def scene(self):
        return self.stack[-1] if self.stack else None

    def push(self, scene):
        self.stack.append(scene)
        scene.on_enter()

    def pop(self):
        if self.stack:
            self.stack.pop()
        if self.scene:
            self.scene.on_enter()

    def replace(self, scene):
        self.stack = [scene]
        scene.on_enter()

    def quit(self):
        self.running = False


def _create_window() -> pygame.Surface:
    """Open a window that adapts to any screen size.

    SCALED keeps the game's logical resolution at 1280x720 and letterboxes it
    onto whatever the real window/monitor size is (mouse coordinates are
    translated automatically). RESIZABLE lets the player drag the window to
    any size; F11 toggles fullscreen. Falls back to a plain window on video
    drivers that don't support scaling (e.g. headless test runs).
    """
    try:
        return pygame.display.set_mode((WIDTH, HEIGHT),
                                       pygame.SCALED | pygame.RESIZABLE)
    except pygame.error:
        return pygame.display.set_mode((WIDTH, HEIGHT))


def selftest() -> int:
    """Headless end-to-end check of a frozen/installed build.

    Verifies the bundled PHP is found and a real level runs through the
    sandbox — no window, no display required. Returns 0 on success.
    """
    print("Debug Dungeon self-test")
    sb = PhpSandbox()
    print(f"  PHP:      {sb.php}")
    if not sb.available:
        print("  FAIL: no PHP runtime found")
        return 1
    levels = load_levels()
    print(f"  levels:   {len(levels)}")
    if not levels:
        print("  FAIL: no level content found")
        return 1
    lv = next((x for x in levels if x.type != "oracle"), None)
    starter = sb.run(lv.code, lv.tests)
    solution = sb.run(lv.solution, lv.tests)
    print(f"  sample:   {lv.id}")
    print(f"  starter:  {'PASS' if starter.passed else 'fails (expected)'}")
    print(f"  solution: {'PASS' if solution.passed else 'FAIL'}")
    ok = solution.passed and not starter.passed and solution.ok
    verdict = "OK — build is self-contained and runnable" if ok else "FAILED"
    print("  RESULT:", verdict)
    # windowed builds have no stdout, so also drop a result file
    try:
        import json as _json
        out = Path(os.environ.get("DD_SELFTEST_OUT") or
                   (Path(tempfile.gettempdir()) / "dd_selftest.json"))
        out.write_text(_json.dumps({
            "ok": ok, "php": sb.php, "levels": len(levels),
            "starter_fails": not starter.passed, "solution_passes": solution.passed,
        }), encoding="utf-8")
    except Exception:
        pass
    return 0 if ok else 1


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    pygame.init()
    pygame.display.set_caption("Debug Dungeon: The ElePHPant's Quest")
    screen = _create_window()
    pygame.key.set_repeat(380, 32)
    clock = pygame.time.Clock()

    game = Game(screen)
    n_levels = len(load_levels())
    if n_levels == 0:
        print("No levels found in content/levels/ — run tools/build_content.py first.")
        return 1

    from .scenes.title import TitleScene
    game.replace(TitleScene(game))

    while game.running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                try:
                    pygame.display.toggle_fullscreen()
                except pygame.error:
                    pass
            elif game.scene:
                game.scene.handle_event(event)
        if game.scene:
            game.scene.update(dt)
            game.scene.draw(screen)
        pygame.display.flip()

    game.save.save()
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
