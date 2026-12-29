"""The walkable 2D zone: tiles that heal, broken objects, monsters, portal."""

from __future__ import annotations

import math
import random

import pygame

from ..constants import (ACCENT, BG_DARK, CYAN, GOLD, GREEN, HEIGHT, RED,
                         TEXT, TEXT_DIM, TILE, WIDTH, font)
from ..content import ZONES, zone_levels
from ..sprites import (byte_sprite, ground_tile, kind_for, monster_sprite,
                       node_sprite, path_tile, portal_sprite)
from ..ui import Particles, draw_panel, ellipsize
from .base import Scene, draw_hud

HUD_H = 46
PLAY_TOP = HUD_H + 8
SPEED = 240
INTERACT_DIST = 62
HEAL_RADIUS = 170
HEAL_SPEED = 340  # px/sec ripple


class WorldScene(Scene):
    def __init__(self, game, zone_num: int):
        super().__init__(game)
        self.zone = ZONES[zone_num - 1]
        self.levels = zone_levels(zone_num)
        self.t = 0.0
        self.particles = Particles()
        self.banner_timer = 0.0
        self.banner_text = ""

        # node positions along a gentle S-curve
        self.nodes = []
        n = max(1, len(self.levels))
        for i, lv in enumerate(self.levels):
            x = 190 + (1010 - 190) * (i / max(1, n - 1)) if n > 1 else 600
            y = 400 + math.sin(i * 1.35 + zone_num) * 150
            y = max(PLAY_TOP + 90, min(HEIGHT - 90, y))
            self.nodes.append({"level": lv, "x": x, "y": y, "kind": kind_for(lv),
                               "heal_t": None})
        self.portal_pos = (1190, 400)

        # tile grid
        self.cols = WIDTH // TILE + 1
        self.rows = HEIGHT // TILE + 1
        rng = random.Random(zone_num * 999)
        self.tile_seed = [[rng.randrange(4) for _ in range(self.cols)] for _ in range(self.rows)]
        self.path_cells = self._compute_path_cells()

        self.px, self.py = 120.0, float(self.nodes[0]["y"] if self.nodes else 400)
        self.facing_left = False
        self.walk_dist = 0.0
        self.moved_once = False

        # pre-heal everything already fixed (instant, no ripple)
        for nd in self.nodes:
            if game.save.is_fixed(nd["level"].id):
                nd["heal_t"] = 1e9

    # ------------------------------------------------------------------ helpers
    def _compute_path_cells(self) -> set:
        cells = set()
        pts = [(120, self.nodes[0]["y"] if self.nodes else 400)] + \
              [(nd["x"], nd["y"]) for nd in self.nodes] + [self.portal_pos]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            steps = int(max(abs(x2 - x1), abs(y2 - y1)) / 10) + 1
            for s in range(steps + 1):
                x = x1 + (x2 - x1) * s / steps
                y = y1 + (y2 - y1) * s / steps
                cells.add((int(x // TILE), int(y // TILE)))
        return cells

    def _node_available(self, idx: int) -> bool:
        if idx == 0:
            return True
        return self.game.save.is_fixed(self.nodes[idx - 1]["level"].id)

    def _nearest_node(self):
        best, best_d = None, 1e9
        for i, nd in enumerate(self.nodes):
            d = math.hypot(self.px - nd["x"], self.py - nd["y"])
            if d < best_d:
                best, best_d = i, d
        return best, best_d

    def all_fixed(self) -> bool:
        return all(self.game.save.is_fixed(nd["level"].id) for nd in self.nodes)

    def on_level_fixed(self, level_id: str):
        """Called when returning from the editor after a success."""
        for nd in self.nodes:
            if nd["level"].id == level_id and nd["heal_t"] is None:
                nd["heal_t"] = 0.0
                self.particles.burst(nd["x"], nd["y"] - 20)
                self.game.tutorial.notify("passed")  # safety: in case editor missed it
        if self.all_fixed():
            self.banner_text = f"ZONE {self.zone.num} RESTORED — the portal hums to life!"
            self.banner_timer = 4.0
            self.game.audio.play("portal")

    # ------------------------------------------------------------------- events
    def handle_event(self, e):
        if self.game.tutorial.handle_event(e, "world"):
            return
        if e.type != pygame.KEYDOWN:
            return
        if e.key == pygame.K_ESCAPE:
            from .zonemap import ZoneMapScene
            self.game.replace(ZoneMapScene(self.game))
        elif e.key == pygame.K_m:
            self.game.save.data["muted"] = self.game.audio.toggle_mute()
            self.game.save.save()
        elif e.key == pygame.K_e:
            self._interact()

    def _interact(self):
        idx, d = self._nearest_node()
        if idx is not None and d < INTERACT_DIST:
            nd = self.nodes[idx]
            if not self._node_available(idx):
                self.game.audio.play("fail")
                self.banner_text = "Fix the previous broken object first!"
                self.banner_timer = 2.0
                return
            self.game.audio.play("select")
            self.game.tutorial.notify("opened_editor")
            lv = nd["level"]
            if lv.type == "oracle":
                from .oracle import OracleScene
                self.game.push(OracleScene(self.game, lv, self))
            else:
                from .editor import EditorScene
                self.game.push(EditorScene(self.game, lv, self))
            return
        # portal?
        pd = math.hypot(self.px - self.portal_pos[0], self.py - self.portal_pos[1])
        if pd < INTERACT_DIST + 20 and self.all_fixed():
            self.game.audio.play("portal")
            if self.zone.num >= 12:
                from .victory import VictoryScene
                self.game.replace(VictoryScene(self.game))
            else:
                from .zonemap import ZoneMapScene
                self.game.replace(ZoneMapScene(self.game))

    # ------------------------------------------------------------------- update
    def update(self, dt):
        self.t += dt
        self.particles.update(dt)
        if self.banner_timer > 0:
            self.banner_timer -= dt

        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        if dx or dy:
            mag = math.hypot(dx, dy)
            self.px += dx / mag * SPEED * dt
            self.py += dy / mag * SPEED * dt
            self.px = max(30, min(WIDTH - 30, self.px))
            self.py = max(PLAY_TOP + 30, min(HEIGHT - 26, self.py))
            self.walk_dist += SPEED * dt
            if dx:
                self.facing_left = dx < 0
            if not self.moved_once:
                self.moved_once = True
                self.game.tutorial.notify("moved")

        for nd in self.nodes:
            if nd["heal_t"] is not None:
                nd["heal_t"] += dt

        idx, d = self._nearest_node()
        if idx is not None and d < INTERACT_DIST and not self.game.save.is_fixed(self.nodes[idx]["level"].id):
            self.game.tutorial.notify("near_node")

    # --------------------------------------------------------------------- draw
    def _tile_healed(self, cx, cy) -> bool:
        wx, wy = cx * TILE + TILE // 2, cy * TILE + TILE // 2
        for nd in self.nodes:
            if nd["heal_t"] is None:
                continue
            reach = min(nd["heal_t"] * HEAL_SPEED, HEAL_RADIUS)
            if math.hypot(wx - nd["x"], wy - nd["y"]) < reach:
                return True
        return False

    def draw(self, screen):
        screen.fill(BG_DARK)
        all_done = self.all_fixed()
        for cy in range(self.rows):
            for cx in range(self.cols):
                healed = all_done or self._tile_healed(cx, cy)
                if (cx, cy) in self.path_cells:
                    screen.blit(path_tile(healed), (cx * TILE, cy * TILE))
                else:
                    screen.blit(ground_tile(self.tile_seed[cy][cx] + cx * 7 + cy * 13, healed),
                                (cx * TILE, cy * TILE))

        # portal
        portal = portal_sprite(all_done, self.t)
        screen.blit(portal, portal.get_rect(center=self.portal_pos))
        plabel = "NEXT ZONE" if all_done else "SEALED"
        surf = font(13, bold=True).render(plabel, True, GREEN if all_done else TEXT_DIM)
        screen.blit(surf, surf.get_rect(center=(self.portal_pos[0], self.portal_pos[1] + 58)))

        # nodes
        near_idx, near_d = self._nearest_node()
        for i, nd in enumerate(self.nodes):
            lv = nd["level"]
            fixed = self.game.save.is_fixed(lv.id)
            available = self._node_available(i)
            spr = node_sprite(nd["kind"], fixed, int(self.t * 2) % 2)
            pos = spr.get_rect(center=(nd["x"], nd["y"]))
            if not fixed and not available:
                spr = spr.copy()
                spr.set_alpha(90)
            screen.blit(spr, pos)

            if not fixed and available:
                # red glitch flicker + hovering monster
                if int(self.t * 6) % 3 != 0:
                    glyph = font(22, bold=True).render("!", True, RED)
                    screen.blit(glyph, (nd["x"] + 26, nd["y"] - 46))
                from ..content import MONSTERS
                fam = MONSTERS.get(lv.monster, {}).get("family", "slime")
                mon = monster_sprite(fam, int(self.t * 3) % 2)
                bob = math.sin(self.t * 2.5 + i) * 6
                screen.blit(mon, mon.get_rect(center=(nd["x"], nd["y"] - 52 + bob)))

            # label — staggered vertically and width-bounded so neighbours
            # can never overlap each other
            name = lv.title if (fixed or available) else "???"
            col = GREEN if fixed else (TEXT if available else TEXT_DIM)
            bold = not fixed and available
            name = ellipsize(name, 13, 168, bold=bold)
            label_y = nd["y"] + (42 if i % 2 == 0 else 62)
            label = font(13, bold=bold).render(name, True, col)
            screen.blit(label, label.get_rect(center=(nd["x"], label_y)))
            if lv.is_boss and not fixed and available:
                b = font(12, bold=True).render("★ BOSS", True, GOLD)
                screen.blit(b, b.get_rect(center=(nd["x"], label_y + 16)))

        # player
        frame = int(self.walk_dist / 22) % 2
        byte = byte_sprite(frame, self.facing_left)
        screen.blit(byte, byte.get_rect(center=(int(self.px), int(self.py))))

        # interact bubble
        if near_idx is not None and near_d < INTERACT_DIST:
            nd = self.nodes[near_idx]
            if not self.game.save.is_fixed(nd["level"].id):
                txt = "[E] Inspect" if self._node_available(near_idx) else "locked"
                bubble = font(15, bold=True).render(txt, True, BG_DARK)
                pad = bubble.get_rect().inflate(14, 8)
                pad.center = (nd["x"], nd["y"] - 88)
                pygame.draw.rect(screen, CYAN if self._node_available(near_idx) else TEXT_DIM,
                                 pad, border_radius=6)
                screen.blit(bubble, bubble.get_rect(center=pad.center))
        pd = math.hypot(self.px - self.portal_pos[0], self.py - self.portal_pos[1])
        if pd < INTERACT_DIST + 20 and all_done:
            bubble = font(15, bold=True).render("[E] Enter portal", True, BG_DARK)
            pad = bubble.get_rect().inflate(14, 8)
            pad.center = (self.portal_pos[0], self.portal_pos[1] - 70)
            pygame.draw.rect(screen, GREEN, pad, border_radius=6)
            screen.blit(bubble, bubble.get_rect(center=pad.center))

        self.particles.draw(screen)

        fixed_n = sum(1 for nd in self.nodes if self.game.save.is_fixed(nd["level"].id))
        draw_hud(screen, self.game,
                 f"Zone {self.zone.num}: {self.zone.name}   ({fixed_n}/{len(self.nodes)} repaired)")
        keys = font(14).render("WASD move   E inspect   Esc map   M mute", True, TEXT_DIM)
        screen.blit(keys, (WIDTH - keys.get_width() - 12, HEIGHT - 24))

        if self.banner_timer > 0:
            rect = pygame.Rect(WIDTH // 2 - 330, 64, 660, 46)
            draw_panel(screen, rect, border=GOLD)
            surf = font(19, bold=True).render(
                ellipsize(self.banner_text, 19, rect.w - 28, bold=True), True, GOLD)
            screen.blit(surf, surf.get_rect(center=rect.center))

        self.game.tutorial.draw(screen, "world")
