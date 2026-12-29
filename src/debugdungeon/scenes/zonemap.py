"""World map: 12 zone cards across 5 acts, plus the Bugdex overlay."""

from __future__ import annotations

import pygame

from ..constants import (ACCENT, BG_DARK, BG_PANEL, BG_PANEL_LT, BORDER, GOLD,
                         GREEN, HEIGHT, RED, TEXT, TEXT_DIM, WIDTH, font)
from ..content import MONSTERS, ZONES, badges_earned, zone_progress, zone_unlocked
from ..sprites import monster_sprite
from ..ui import draw_panel, ellipsize, wrap_text
from .base import Scene, draw_hud

COLS, ROWS = 4, 3
CARD_W, CARD_H = 288, 168
GAP = 14
GRID_X = (WIDTH - COLS * CARD_W - (COLS - 1) * GAP) // 2
GRID_Y = 118


class ZoneMapScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.sel = self._first_incomplete()
        self.bugdex = False
        self.bugdex_scroll = 0
        self.t = 0.0

    def _first_incomplete(self) -> int:
        for z in ZONES:
            if not zone_unlocked(z.num, self.game.save):
                return max(0, z.num - 2)
            fixed, total = zone_progress(z.num, self.game.save)
            if fixed < total:
                return z.num - 1
        return 0

    def handle_event(self, e):
        if self.bugdex:
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_b):
                self.bugdex = False
            elif e.type == pygame.MOUSEWHEEL:
                self.bugdex_scroll = max(0, self.bugdex_scroll - e.y * 40)
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_DOWN, pygame.K_s):
                self.bugdex_scroll += 40
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_UP, pygame.K_w):
                self.bugdex_scroll = max(0, self.bugdex_scroll - 40)
            return

        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_LEFT, pygame.K_a):
                self.sel = (self.sel - 1) % 12
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                self.sel = (self.sel + 1) % 12
            elif e.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - COLS) % 12
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + COLS) % 12
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                self._enter(self.sel + 1)
            elif e.key == pygame.K_b:
                self.bugdex = True
                self.bugdex_scroll = 0
                self.game.audio.play("select")
            elif e.key == pygame.K_m:
                self.game.save.data["muted"] = self.game.audio.toggle_mute()
                self.game.save.save()
            elif e.key == pygame.K_ESCAPE:
                from .title import TitleScene
                self.game.replace(TitleScene(self.game))
            if e.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                         pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s):
                self.game.audio.play("blip")
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i in range(12):
                if self._card_rect(i).collidepoint(e.pos):
                    self.sel = i
                    self._enter(i + 1)
                    break

    def _enter(self, zone_num: int):
        if not zone_unlocked(zone_num, self.game.save):
            self.game.audio.play("fail")
            return
        from .world import WorldScene
        self.game.audio.play("select")
        self.game.replace(WorldScene(self.game, zone_num))

    def _card_rect(self, i: int) -> pygame.Rect:
        col, row = i % COLS, i // COLS
        return pygame.Rect(GRID_X + col * (CARD_W + GAP), GRID_Y + row * (CARD_H + GAP),
                           CARD_W, CARD_H)

    def update(self, dt):
        self.t += dt

    def draw(self, screen):
        screen.fill(BG_DARK)
        draw_hud(screen, self.game, "Serverland — World Map")

        badges = badges_earned(self.game.save)
        sub = "Badges: " + (", ".join(badges) if badges else "none yet")
        surf = font(15).render(sub, True, GOLD if badges else TEXT_DIM)
        screen.blit(surf, (14, 58))
        keys = font(15).render("Arrows = choose   Enter = travel   B = Bugdex   Esc = title", True, TEXT_DIM)
        screen.blit(keys, (WIDTH - keys.get_width() - 14, 58))

        save = self.game.save
        for i, zone in enumerate(ZONES):
            rect = self._card_rect(i)
            unlocked = zone_unlocked(zone.num, save)
            fixed, total = zone_progress(zone.num, save)
            complete = total > 0 and fixed >= total
            selected = i == self.sel

            bg = BG_PANEL_LT if unlocked else (22, 24, 34)
            border = ACCENT if selected else (GREEN if complete else BORDER)
            draw_panel(screen, rect, color=bg, border=border, border_w=3 if selected else 2)

            numcol = GREEN if complete else (ACCENT if unlocked else TEXT_DIM)
            screen.blit(font(15, bold=True).render(f"ZONE {zone.num}", True, numcol), (rect.x + 12, rect.y + 10))
            act = font(12).render(zone.act_name.split("—")[0].strip(), True, TEXT_DIM)
            screen.blit(act, (rect.right - act.get_width() - 12, rect.y + 12))
            screen.blit(font(20, bold=True).render(
                ellipsize(zone.name, 20, CARD_W - 24, bold=True),
                True, TEXT if unlocked else TEXT_DIM), (rect.x + 12, rect.y + 30))
            screen.blit(font(14).render(
                ellipsize(zone.tagline, 14, CARD_W - 24), True, TEXT_DIM),
                (rect.x + 12, rect.y + 58))
            for j, ln in enumerate(wrap_text(zone.concepts, 13, CARD_W - 24)[:2]):
                screen.blit(font(13).render(ln, True, (110, 150, 200) if unlocked else TEXT_DIM), (rect.x + 12, rect.y + 82 + j * 17))

            if unlocked:
                bar = pygame.Rect(rect.x + 12, rect.bottom - 32, CARD_W - 24, 12)
                pygame.draw.rect(screen, BG_DARK, bar, border_radius=6)
                if total:
                    fill = bar.copy()
                    fill.w = int(bar.w * fixed / total)
                    pygame.draw.rect(screen, GREEN if complete else ACCENT, fill, border_radius=6)
                pygame.draw.rect(screen, BORDER, bar, 1, border_radius=6)
                txt = font(13).render(f"{fixed}/{total} repaired" + ("  ✓ COMPLETE" if complete else ""), True,
                                      GREEN if complete else TEXT_DIM)
                screen.blit(txt, (rect.x + 12, rect.bottom - 18))
            else:
                lock = font(15, bold=True).render(
                    ellipsize("LOCKED — finish the previous zone", 15,
                              CARD_W - 24, bold=True), True, RED)
                screen.blit(lock, (rect.x + 12, rect.bottom - 28))

        if self.bugdex:
            self._draw_bugdex(screen)

    def _draw_bugdex(self, screen):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 10, 16, 225))
        screen.blit(overlay, (0, 0))
        rect = pygame.Rect(WIDTH // 2 - 420, 60, 840, HEIGHT - 120)
        draw_panel(screen, rect, color=BG_PANEL)
        title = font(26, bold=True).render("BUGDEX — Field Guide to the Errors of Serverland", True, GOLD)
        screen.blit(title, (rect.x + 20, rect.y + 14))
        caught = self.game.save.data.get("bugdex", [])
        sub = font(15).render(f"{len(caught)}/{len(MONSTERS)} catalogued   (wheel/arrows to scroll, Esc to close)", True, TEXT_DIM)
        screen.blit(sub, (rect.x + 20, rect.y + 48))

        clip = rect.inflate(-24, -110)
        clip.y = rect.y + 80
        screen.set_clip(clip)
        y = clip.y - self.bugdex_scroll
        for mid, info in MONSTERS.items():
            known = mid in caught
            row_h = 84
            if y + row_h > clip.y and y < clip.bottom:
                spr = monster_sprite(info["family"], int(self.t * 3) % 2)
                if not known:
                    spr = spr.copy()
                    spr.fill((60, 60, 70, 255), special_flags=pygame.BLEND_RGBA_MULT)
                screen.blit(spr, (rect.x + 26, y + 12))
                name = info["name"] if known else "???"
                screen.blit(font(19, bold=True).render(name, True, TEXT if known else TEXT_DIM), (rect.x + 96, y + 6))
                screen.blit(font(14).render(info["error"] if known else "Undiscovered", True, RED if known else TEXT_DIM), (rect.x + 96, y + 30))
                lore = info["lore"] if known else "Defeat this creature to learn its ways."
                for j, ln in enumerate(wrap_text(lore, 14, rect.w - 130)[:2]):
                    screen.blit(font(14).render(ln, True, TEXT_DIM), (rect.x + 96, y + 48 + j * 17))
            y += row_h
        screen.set_clip(None)
        max_scroll = max(0, len(MONSTERS) * 84 - clip.h)
        self.bugdex_scroll = min(self.bugdex_scroll, max_scroll)
