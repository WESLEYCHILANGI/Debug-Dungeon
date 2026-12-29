"""Oracle Trial: read working code, predict its output before it runs."""

from __future__ import annotations

import threading

import pygame

from ..constants import (ACCENT, BG_DARK, BG_PANEL_LT, BORDER, CYAN, GOLD,
                         GREEN, HEIGHT, RED, TEXT, TEXT_DIM, WIDTH, font)
from ..highlight import highlight_all
from ..ui import Particles, draw_panel, ellipsize, wrap_text
from .base import Scene, draw_hud

CODE_RECT = pygame.Rect(16, 100, 690, 556)
SIDE_X = 722
SIDE_W = 542


class OracleScene(Scene):
    def __init__(self, game, level, world):
        super().__init__(game)
        self.level = level
        self.world = world
        self.t = 0.0
        self.chosen: set[int] = set()      # wrong picks so far
        self.state = "asking"              # asking | running | done
        self.actual_output = None
        self.summary = None
        self.done_timer = None
        self.particles = Particles()
        self._thread = None
        self._run_result = None
        self.mono = font(17, mono=True)
        self.hl = highlight_all(level.code.split("\n"))

    def _choice_rect(self, i: int) -> pygame.Rect:
        base_y = 210
        return pygame.Rect(SIDE_X, base_y + i * 96, SIDE_W, 84)

    def handle_event(self, e):
        if self.done_timer is not None:
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.done_timer = 0
            return
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                self.game.pop()
                return
            if self.state == "asking" and pygame.K_1 <= e.key <= pygame.K_4:
                self._pick(e.key - pygame.K_1)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.state == "asking":
            for i in range(len(self.level.choices)):
                if self._choice_rect(i).collidepoint(e.pos):
                    self._pick(i)
                    break

    def _pick(self, i: int):
        if i in self.chosen or i >= len(self.level.choices):
            return
        self.game.save.record_attempt(self.level.id)
        if i == self.level.correct:
            self.game.audio.play("select")
            self.state = "running"
            code = self.level.code

            def work():
                self._run_result = self.game.sandbox.run(code, [])

            self._thread = threading.Thread(target=work, daemon=True)
            self._thread.start()
        else:
            self.chosen.add(i)
            self.game.audio.play("fail")
            self.game.save.record_failure(self.level.id)

    def update(self, dt):
        self.t += dt
        self.particles.update(dt)
        if self._thread is not None and not self._thread.is_alive():
            res = self._run_result
            self._thread = None
            self.actual_output = (res.output if res and res.ok else "(sandbox error)").strip()
            self.state = "done"
            self.summary = self.game.save.record_success(self.level, assisted=False)
            self.game.audio.play("success")
            self.particles.burst(WIDTH // 2, HEIGHT // 2, count=36)
            self.done_timer = 3.0
            self.world.on_level_fixed(self.level.id)
        if self.done_timer is not None:
            self.done_timer -= dt
            if self.done_timer <= 0:
                self.game.pop()

    def draw(self, screen):
        screen.fill(BG_DARK)
        draw_hud(screen, self.game, f"Oracle Trial — {self.level.title}")
        sub = font(15, bold=True).render(
            "This code WORKS. Predict what it prints — then it runs for real.", True, CYAN)
        screen.blit(sub, (16, 62))

        # code panel (read-only, clipped)
        draw_panel(screen, CODE_RECT, color=(18, 20, 32))
        screen.set_clip(CODE_RECT.inflate(-6, -8))
        line_h = self.mono.get_height() + 4
        y = CODE_RECT.y + 10
        for i, spans in enumerate(self.hl):
            if y > CODE_RECT.bottom - line_h:
                break
            num = self.mono.render(str(i + 1).rjust(3), True, TEXT_DIM)
            screen.blit(num, (CODE_RECT.x + 8, y))
            x = CODE_RECT.x + 54
            for t, color in spans:
                if t:
                    surf = self.mono.render(t, True, color)
                    screen.blit(surf, (x, y))
                    x += surf.get_width()
            y += line_h
        screen.set_clip(None)

        # question + choices
        q = font(18, bold=True).render("What appears in the Trunk Terminal?", True, GOLD)
        screen.blit(q, (SIDE_X, 170))
        for i, choice in enumerate(self.level.choices):
            rect = self._choice_rect(i)
            wrong = i in self.chosen
            is_correct_reveal = self.state == "done" and i == self.level.correct
            border = RED if wrong else (GREEN if is_correct_reveal else BORDER)
            draw_panel(screen, rect, color=(26, 22, 26) if wrong else BG_PANEL_LT,
                       border=border)
            key = font(15, bold=True).render(f"{i + 1}", True, ACCENT if not wrong else TEXT_DIM)
            screen.blit(key, (rect.x + 12, rect.y + 8))
            ty = rect.y + 8
            display = choice if choice.strip() else "(no output)"
            screen.set_clip(rect.inflate(-8, -6))
            for ln in display.split("\n")[:3]:
                ln = ellipsize(ln, 15, rect.w - 76, mono=True)
                surf = font(15, mono=True).render(ln, True, TEXT_DIM if wrong else TEXT)
                screen.blit(surf, (rect.x + 38, ty))
                ty += 20
            screen.set_clip(None)
            if wrong:
                x = font(15, bold=True).render("✗", True, RED)
                screen.blit(x, (rect.right - 26, rect.y + 8))

        if self.state == "running":
            surf = font(17, bold=True).render("Consulting the Oracle" + "." * (int(self.t * 4) % 4), True, CYAN)
            screen.blit(surf, (SIDE_X, HEIGHT - 80))
        if self.chosen and self.state == "asking":
            surf = font(15).render("Not quite — trace the code line by line, then try again.", True, RED)
            screen.blit(surf, (SIDE_X, HEIGHT - 80))
        keys = font(14).render("1–4 or click to answer   Esc = back", True, TEXT_DIM)
        screen.blit(keys, (SIDE_X, HEIGHT - 40))

        self.particles.draw(screen)

        if self.done_timer is not None and self.summary:
            rect = pygame.Rect(WIDTH // 2 - 320, HEIGHT // 2 - 90, 640, 180)
            draw_panel(screen, rect, color=(18, 34, 26), border=GREEN, radius=12)
            t1 = font(30, bold=True).render("THE ORACLE NODS", True, GREEN)
            screen.blit(t1, t1.get_rect(center=(rect.centerx, rect.y + 34)))
            t2 = font(16, mono=True).render(
                ellipsize(f"real output: {self.actual_output!r}", 16, rect.w - 32,
                          mono=True), True, TEXT)
            screen.blit(t2, t2.get_rect(center=(rect.centerx, rect.y + 76)))
            s = self.summary
            t3 = font(20).render(f"+{s['xp']} XP   +{s['coins']} coins", True, GOLD)
            screen.blit(t3, t3.get_rect(center=(rect.centerx, rect.y + 112)))
            t4 = font(14).render("(Enter)", True, TEXT_DIM)
            screen.blit(t4, t4.get_rect(center=(rect.centerx, rect.y + 148)))
