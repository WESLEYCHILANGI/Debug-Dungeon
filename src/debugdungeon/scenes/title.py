"""Title screen: New Game / Continue / Quit."""

from __future__ import annotations

import math

import pygame

from ..constants import (ACCENT, BG_DARK, GOLD, GREEN, HEIGHT, RED, TEXT,
                         TEXT_DIM, WIDTH, font)
from ..sprites import byte_sprite
from ..ui import draw_panel
from .base import Scene


class TitleScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.t = 0.0
        self.sel = 0
        self.confirm_reset = False
        self.has_progress = bool(game.save.data.get("levels")) or game.save.data.get("tutorial_done")
        self.options = (["Continue"] if self.has_progress else []) + ["New Game", "Quit"]

    def handle_event(self, e):
        if e.type != pygame.KEYDOWN:
            return
        if self.confirm_reset:
            if e.key == pygame.K_y:
                self.game.save.reset()
                self.game.tutorial.idx = 0
                self._start()
            elif e.key in (pygame.K_n, pygame.K_ESCAPE):
                self.confirm_reset = False
            return
        if e.key in (pygame.K_UP, pygame.K_w):
            self.sel = (self.sel - 1) % len(self.options)
            self.game.audio.play("blip")
        elif e.key in (pygame.K_DOWN, pygame.K_s):
            self.sel = (self.sel + 1) % len(self.options)
            self.game.audio.play("blip")
        elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
            choice = self.options[self.sel]
            self.game.audio.play("select")
            if choice == "Quit":
                self.game.quit()
            elif choice == "Continue":
                self._start()
            elif choice == "New Game":
                if self.has_progress:
                    self.confirm_reset = True
                else:
                    self._start()
        elif e.key == pygame.K_ESCAPE:
            self.game.quit()
        elif e.key == pygame.K_m:
            self._toggle_mute()

    def _toggle_mute(self):
        self.game.save.data["muted"] = self.game.audio.toggle_mute()
        self.game.save.save()

    def _start(self):
        from .world import WorldScene
        from .zonemap import ZoneMapScene
        if self.game.tutorial.active:
            self.game.replace(WorldScene(self.game, 1))
        else:
            self.game.replace(ZoneMapScene(self.game))

    def update(self, dt):
        self.t += dt

    def draw(self, screen):
        screen.fill(BG_DARK)
        # drifting code rain in the background
        for i in range(26):
            x = (i * 137 + int(self.t * 22) * (1 + i % 3)) % WIDTH
            y = (i * 91 + int(self.t * 34)) % HEIGHT
            ch = "<?php{};$=>()[]"[i % 15]
            surf = font(16, mono=True).render(ch, True, (40, 46, 68))
            screen.blit(surf, (x, y))

        cy = 150
        t1 = font(64, bold=True).render("DEBUG DUNGEON", True, ACCENT)
        screen.blit(t1, t1.get_rect(center=(WIDTH // 2, cy)))
        t2 = font(24).render("The ElePHPant's Quest", True, GOLD)
        screen.blit(t2, t2.get_rect(center=(WIDTH // 2, cy + 52)))
        t3 = font(17).render("Learn PHP by fixing the broken code of a shattered world", True, TEXT_DIM)
        screen.blit(t3, t3.get_rect(center=(WIDTH // 2, cy + 86)))

        # bouncing Byte
        byte = byte_sprite(int(self.t * 4) % 2)
        bob = math.sin(self.t * 3) * 8
        screen.blit(byte, byte.get_rect(center=(WIDTH // 2, cy + 170 + bob)))

        # menu
        my = cy + 260
        for i, opt in enumerate(self.options):
            selected = i == self.sel
            col = TEXT if selected else TEXT_DIM
            label = ("»  " if selected else "   ") + opt + ("  «" if selected else "")
            surf = font(26, bold=selected).render(label, True, col)
            screen.blit(surf, surf.get_rect(center=(WIDTH // 2, my + i * 44)))

        if self.confirm_reset:
            rect = pygame.Rect(WIDTH // 2 - 260, HEIGHT // 2 - 60, 520, 120)
            draw_panel(screen, rect, border=RED)
            w1 = font(20, bold=True).render("Erase existing progress and start over?", True, TEXT)
            w2 = font(18).render("Y = yes, erase    N = cancel", True, TEXT_DIM)
            screen.blit(w1, w1.get_rect(center=(rect.centerx, rect.centery - 18)))
            screen.blit(w2, w2.get_rect(center=(rect.centerx, rect.centery + 18)))

        # PHP status footer
        php_ok = self.game.sandbox.available
        status = f"PHP sandbox: {self.game.sandbox.php}" if php_ok else \
            "PHP NOT FOUND — install PHP and add it to PATH to play"
        surf = font(14).render(status, True, GREEN if php_ok else RED)
        screen.blit(surf, (14, HEIGHT - 26))
        hint = font(14).render("Enter = select   M = mute   Esc = quit", True, TEXT_DIM)
        screen.blit(hint, (WIDTH - hint.get_width() - 14, HEIGHT - 26))
