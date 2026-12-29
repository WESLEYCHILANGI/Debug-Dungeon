"""First-run tutorial: a sequence of guided steps overlaid on the game.

Scenes report events with notify(); click-through steps advance on
Enter / Space / click, action steps advance when the player actually does
the thing. State is persisted so the tutorial runs exactly once.
"""

from __future__ import annotations

import pygame

from .constants import ACCENT, CYAN, HEIGHT, TEXT, WIDTH, font
from .ui import draw_panel, wrap_text

STEPS = [
    # (id, where, trigger, text)
    ("welcome",  "world",  "click",
     "Welcome to Serverland, Byte! The Great Parse Error has corrupted the world's "
     "PHP code. Every broken thing you see is a real script with a real bug — and "
     "you are the only one who can fix them.  (Enter to continue)"),
    ("move",     "world",  "moved",
     "Let's get moving. Walk with WASD or the Arrow Keys."),
    ("approach", "world",  "near_node",
     "See that flickering red object with a monster hovering over it? That's broken "
     "code made flesh. Walk up to it."),
    ("inspect",  "world",  "opened_editor",
     "Press E to inspect it with your Code Lens."),
    ("goal",     "editor", "click",
     "This is the Code Lens. The GOAL panel (top right) tells you what this code "
     "SHOULD do. Always read the goal first.  (Enter to continue)"),
    ("editor",   "editor", "click",
     "The left panel is the object's real PHP source — and it has a bug. Click "
     "anywhere in the code to place your cursor and edit it, just like a text "
     "editor.  (Enter to continue)"),
    ("run",      "editor", "ran",
     "Now press CTRL+ENTER (or click RUN) to execute the code in the Trunk Terminal."),
    ("console",  "editor", "passed",
     "The Trunk Terminal (bottom right) shows what happened. Errors are red and "
     "name the line that upset PHP — that's your treasure map. Fix the code and "
     "run it again until every check passes. Stuck? Ctrl+H gives you a hint."),
    ("done",     "world",  "click",
     "You fixed it — look, the world is healing! Keep heading right and repair "
     "everything to open the portal to the next zone. Good luck, Byte!  "
     "(Enter to continue)"),
]


class Tutorial:
    def __init__(self, game):
        self.game = game
        self.idx = 0 if not game.save.data.get("tutorial_done") else len(STEPS)

    @property
    def active(self) -> bool:
        return self.idx < len(STEPS)

    @property
    def step(self):
        return STEPS[self.idx] if self.active else None

    def _advance(self):
        self.idx += 1
        self.game.audio.play("select")
        if not self.active:
            self.game.save.data["tutorial_done"] = True
            self.game.save.save()

    def notify(self, event_name: str):
        if self.active and self.step[2] == event_name:
            self._advance()

    def handle_event(self, event, where: str) -> bool:
        """Consume Enter/Space/click for click-through steps. Returns True if consumed."""
        if not self.active or self.step[1] != where or self.step[2] != "click":
            return False
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self._advance()
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._advance()
            return True
        return False

    def draw(self, screen, where: str):
        if not self.active or self.step[1] != where:
            return
        _, _, trigger, text = self.step
        lines = wrap_text(text, 18, 640)
        h = 30 + len(lines) * 24 + 14
        rect = pygame.Rect(WIDTH // 2 - 350, HEIGHT - h - 24, 700, h)
        draw_panel(screen, rect, color=(20, 24, 38), border=CYAN, radius=10)
        title = font(14, bold=True).render("TUTORIAL", True, CYAN)
        screen.blit(title, (rect.x + 14, rect.y + 8))
        y = rect.y + 30
        for ln in lines:
            surf = font(18).render(ln, True, TEXT)
            screen.blit(surf, (rect.x + 14, y))
            y += 24
        if trigger == "click":
            pygame.draw.polygon(screen, ACCENT, [
                (rect.right - 26, rect.bottom - 16),
                (rect.right - 14, rect.bottom - 16),
                (rect.right - 20, rect.bottom - 9)])
