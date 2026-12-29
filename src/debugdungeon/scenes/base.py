"""Scene base class and the shared HUD bar."""

from __future__ import annotations

import pygame

from ..constants import (ACCENT, BG_PANEL, BORDER, GOLD, GREEN, ORANGE, TEXT,
                         TEXT_DIM, WIDTH, font)


class Scene:
    def __init__(self, game):
        self.game = game

    def on_enter(self):
        pass

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, screen):
        pass


def draw_hud(screen, game, subtitle: str = ""):
    """Top status bar: XP / coins / combo / streak."""
    from ..ui import ellipsize
    pygame.draw.rect(screen, BG_PANEL, (0, 0, WIDTH, 46))
    pygame.draw.line(screen, BORDER, (0, 46), (WIDTH, 46))
    save = game.save

    x = 14
    label = ellipsize(subtitle or "Debug Dungeon", 19, WIDTH - 620, bold=True)
    t = font(19, bold=True).render(label, True, TEXT)
    screen.blit(t, (x, 11))

    right_items = [
        (f"Lv {save.player_level}", ACCENT),
        (f"XP {save.xp}", TEXT),
        (f"¢ {save.coins}", GOLD),
        (f"Combo x{1.0 + 0.15 * save.combo:.2f}" if save.combo else "Combo –", GREEN if save.combo else TEXT_DIM),
        (f"Streak {save.streak}", ORANGE if save.streak else TEXT_DIM),
        ("MUTED" if game.audio.muted else "", TEXT_DIM),
    ]
    rx = WIDTH - 14
    for label, color in reversed(right_items):
        if not label:
            continue
        surf = font(16, bold=True).render(label, True, color)
        rx -= surf.get_width()
        screen.blit(surf, (rx, 13))
        rx -= 22
