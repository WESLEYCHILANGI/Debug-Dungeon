"""Procedural pixel art: Byte the elephant, monsters, tiles and world objects.

Everything is drawn onto small surfaces and scaled 3x with nearest-neighbour,
so the game needs no image assets at all.
"""

from __future__ import annotations

import math
import random

import pygame

from .constants import GRASS_CORRUPT, GRASS_HEALED, PATH_CORRUPT, PATH_HEALED, TILE

_cache: dict = {}


def _surf(w: int, h: int) -> pygame.Surface:
    return pygame.Surface((w, h), pygame.SRCALPHA)


def _scale(s: pygame.Surface, factor: int = 3) -> pygame.Surface:
    return pygame.transform.scale(s, (s.get_width() * factor, s.get_height() * factor))


# ---- Byte the elephant -------------------------------------------------------

def byte_sprite(frame: int = 0, facing_left: bool = False) -> pygame.Surface:
    key = ("byte", frame % 2, facing_left)
    if key in _cache:
        return _cache[key]
    s = _surf(20, 16)
    body = (86, 156, 255)
    dark = (58, 112, 200)
    belly = (150, 195, 255)
    bob = frame % 2
    # legs
    for lx in (4, 9, 13):
        pygame.draw.rect(s, dark, (lx, 12 + (bob if lx == 9 else 0), 3, 4 - (bob if lx == 9 else 0)))
    # body
    pygame.draw.ellipse(s, body, (2, 3 + bob, 14, 10))
    pygame.draw.ellipse(s, belly, (5, 8 + bob, 8, 4))
    # head
    pygame.draw.circle(s, body, (15, 6 + bob), 4)
    # ear
    pygame.draw.circle(s, dark, (13, 4 + bob), 3)
    pygame.draw.circle(s, body, (13, 4 + bob), 2)
    # trunk (curls down then forward)
    pygame.draw.rect(s, body, (18, 6 + bob, 2, 5))
    pygame.draw.rect(s, body, (18, 10 + bob, 2, 2))
    # eye
    s.set_at((16, 5 + bob), (20, 24, 40))
    # tail
    pygame.draw.rect(s, dark, (1, 6 + bob, 2, 2))
    out = _scale(s)
    if facing_left:
        out = pygame.transform.flip(out, True, False)
    _cache[key] = out
    return out


# ---- monsters ---------------------------------------------------------------

def monster_sprite(family: str, frame: int = 0) -> pygame.Surface:
    key = ("mon", family, frame % 2)
    if key in _cache:
        return _cache[key]
    s = _surf(18, 16)
    f = frame % 2

    if family == "slime":                       # Parsey: spiky red slime
        col, spike = (235, 80, 90), (255, 140, 150)
        pygame.draw.ellipse(s, col, (2, 6 - f, 14, 9 + f))
        for i, sx in enumerate((3, 7, 11)):
            pygame.draw.polygon(s, spike, [(sx, 7 - f), (sx + 2, 2 - f + (i % 2)), (sx + 4, 7 - f)])
        s.set_at((6, 10), (255, 255, 255)); s.set_at((11, 10), (255, 255, 255))
        s.set_at((6, 11), (30, 10, 10)); s.set_at((11, 11), (30, 10, 10))
    elif family == "ghost":                     # Nully: translucent ghost
        col = (200, 210, 235, 130 + 40 * f)
        pygame.draw.circle(s, col, (9, 7), 6)
        pygame.draw.rect(s, col, (3, 7, 12, 6))
        for gx in (4, 8, 12):
            pygame.draw.polygon(s, col, [(gx, 13), (gx + 2, 16), (gx + 3, 13)])
        s.set_at((7, 6), (40, 40, 70)); s.set_at((11, 6), (40, 40, 70))
    elif family == "wyrm":                      # Loopwyrm: snake biting tail
        col, col2 = (130, 220, 130), (60, 160, 90)
        pygame.draw.circle(s, col, (9, 8), 7, 3)
        pygame.draw.circle(s, col2, (9 + 5, 8 - 3 + f), 3)  # head on the ring
        s.set_at((15, 5 + f), (20, 40, 20))
    elif family == "twins":                     # Typo Twins: two imps
        for off, col in ((0, (255, 170, 90)), (9, (255, 150, 70))):
            pygame.draw.rect(s, col, (2 + off, 6 + f, 7, 8))
            pygame.draw.polygon(s, col, [(3 + off, 6 + f), (4 + off, 2 + f), (6 + off, 6 + f)])
            s.set_at((4 + off, 9 + f), (40, 20, 10))
    elif family == "imp":                       # Off-By-Wan / Shuffler
        col = (255, 190, 90)
        pygame.draw.rect(s, col, (4 + f, 5, 9, 9))
        pygame.draw.polygon(s, col, [(5 + f, 5), (6 + f, 1), (8 + f, 5)])
        pygame.draw.polygon(s, col, [(9 + f, 5), (11 + f, 1), (12 + f, 5)])
        s.set_at((7 + f, 8), (60, 30, 0)); s.set_at((10 + f, 8), (60, 30, 0))
    elif family == "vulture":                   # Deprecat
        col = (170, 150, 190)
        pygame.draw.ellipse(s, col, (4, 6, 10, 7))
        pygame.draw.circle(s, col, (13, 5), 3)
        pygame.draw.polygon(s, (220, 180, 90), [(15, 5), (18, 6), (15, 7)])
        pygame.draw.polygon(s, col, [(4, 8), (0, 4 + 2 * f), (6, 7)])
    elif family == "golem":                     # Diamond Golem
        col, gem = (150, 160, 180), (120, 230, 230)
        pygame.draw.rect(s, col, (4, 4, 10, 11))
        pygame.draw.rect(s, col, (2, 6, 3, 6)); pygame.draw.rect(s, col, (13, 6, 3, 6))
        pygame.draw.polygon(s, gem, [(9, 6), (12, 9), (9, 12), (6, 9)])
        s.set_at((7, 5), (240, 90, 90)); s.set_at((11, 5), (240, 90, 90))
    else:                                       # boss: big glitchy skull
        col = (235, 90, 110) if f == 0 else (255, 130, 150)
        pygame.draw.circle(s, col, (9, 7), 7)
        pygame.draw.rect(s, col, (4, 8, 11, 6))
        pygame.draw.rect(s, (20, 10, 16), (5, 5, 3, 3))
        pygame.draw.rect(s, (20, 10, 16), (11, 5, 3, 3))
        for tx in (6, 9, 12):
            pygame.draw.rect(s, (20, 10, 16), (tx, 12, 1, 2))
    out = _scale(s)
    _cache[key] = out
    return out


# ---- ground tiles ------------------------------------------------------------

def ground_tile(seed: int, healed: bool) -> pygame.Surface:
    key = ("tile", seed % 4, healed)
    if key in _cache:
        return _cache[key]
    rng = random.Random(seed % 4)
    pal = GRASS_HEALED if healed else GRASS_CORRUPT
    s = pygame.Surface((TILE, TILE))
    s.fill(pal[seed % len(pal)])
    for _ in range(10):
        x, y = rng.randrange(TILE), rng.randrange(TILE)
        c = pal[rng.randrange(len(pal))]
        if not healed and rng.random() < 0.35:
            c = (90, 90, 104) if rng.random() < 0.5 else (30, 30, 36)  # static noise
        pygame.draw.rect(s, c, (x, y, 2, 2))
    if healed and rng.random() < 0.6:
        gx, gy = rng.randrange(4, TILE - 4), rng.randrange(4, TILE - 4)
        pygame.draw.line(s, (90, 170, 100), (gx, gy), (gx, gy - 3))
    _cache[key] = s
    return s


def path_tile(healed: bool) -> pygame.Surface:
    key = ("path", healed)
    if key in _cache:
        return _cache[key]
    s = pygame.Surface((TILE, TILE))
    s.fill(PATH_HEALED if healed else PATH_CORRUPT)
    rng = random.Random(7)
    for _ in range(8):
        x, y = rng.randrange(TILE), rng.randrange(TILE)
        shade = (150, 128, 88) if healed else (78, 74, 84)
        pygame.draw.rect(s, shade, (x, y, 3, 2))
    _cache[key] = s
    return s


# ---- world objects -----------------------------------------------------------

def node_sprite(kind: str, fixed: bool, frame: int = 0) -> pygame.Surface:
    key = ("node", kind, fixed, frame % 2)
    if key in _cache:
        return _cache[key]
    s = _surf(20, 20)
    ok = (110, 200, 120)
    bad = (120, 110, 120)
    glow = (86, 220, 130) if fixed else (240, 90, 90)

    if kind == "sign":
        pygame.draw.rect(s, (140, 100, 60), (9, 8, 3, 10))
        pygame.draw.rect(s, (180, 140, 90) if fixed else bad, (3, 2, 15, 8))
        pygame.draw.rect(s, (90, 60, 30), (3, 2, 15, 8), 1)
        for ly in (4, 6):
            pygame.draw.line(s, (60, 40, 20) if fixed else (70, 70, 80), (5, ly), (15, ly))
    elif kind == "bridge":
        for i in range(5):
            pygame.draw.rect(s, (170, 130, 80) if fixed else bad, (1 + i * 4, 8, 3, 8))
        pygame.draw.line(s, (120, 90, 50) if fixed else (90, 90, 100), (0, 8), (20, 8), 2)
    elif kind == "door":
        pygame.draw.rect(s, (110, 90, 140) if fixed else bad, (4, 3, 12, 16))
        pygame.draw.rect(s, (70, 50, 100), (4, 3, 12, 16), 2)
        pygame.draw.circle(s, glow, (13, 11), 1)
    elif kind == "machine":
        pygame.draw.rect(s, (100, 110, 130) if fixed else bad, (3, 6, 14, 12))
        pygame.draw.rect(s, (60, 70, 90), (3, 6, 14, 12), 1)
        pygame.draw.circle(s, glow, (10, 12), 3)
        pygame.draw.rect(s, (60, 70, 90), (7, 2, 6, 4))
    elif kind == "npc":
        col = (230, 200, 160) if fixed else (150, 140, 150)
        pygame.draw.circle(s, col, (10, 6), 4)
        pygame.draw.rect(s, (120, 80, 160) if fixed else bad, (6, 10, 9, 9))
        s.set_at((9, 5), (30, 30, 40)); s.set_at((12, 5), (30, 30, 40))
    elif kind == "chest":
        pygame.draw.rect(s, (160, 110, 60) if fixed else bad, (3, 8, 14, 9))
        pygame.draw.rect(s, (200, 160, 60) if fixed else (100, 100, 110), (3, 8, 14, 3))
        pygame.draw.rect(s, glow, (9, 10, 2, 3))
    else:  # crystal
        pygame.draw.polygon(s, (140, 220, 230) if fixed else bad,
                            [(10, 1), (16, 9), (10, 19), (4, 9)])
        pygame.draw.polygon(s, (255, 255, 255, 90), [(10, 1), (13, 9), (10, 19), (8, 9)])
    if fixed:
        pygame.draw.circle(s, ok, (17, 3), 2)
    out = _scale(s)
    _cache[key] = out
    return out


def portal_sprite(active: bool, t: float) -> pygame.Surface:
    s = _surf(24, 30)
    base = (86, 220, 130) if active else (80, 84, 100)
    pygame.draw.ellipse(s, base, (2, 2, 20, 26), 3)
    if active:
        for i in range(5):
            ang = t * 3 + i * 1.256
            x = 12 + math.cos(ang) * 6
            y = 15 + math.sin(ang) * 9
            pygame.draw.circle(s, (150, 255, 190), (int(x), int(y)), 2)
    return _scale(s)


NODE_KINDS = ["sign", "bridge", "door", "machine", "npc", "chest", "crystal"]


def kind_for(level) -> str:
    return NODE_KINDS[hash(level.id) % len(NODE_KINDS)]
