"""Shared constants: window, palette, fonts."""

from __future__ import annotations

import pygame

WIDTH, HEIGHT = 1280, 720
FPS = 60
TILE = 32

# ---- palette ----------------------------------------------------------------
BG_DARK       = (16, 18, 28)
BG_PANEL      = (24, 27, 40)
BG_PANEL_LT   = (33, 37, 54)
BORDER        = (70, 78, 110)
TEXT          = (222, 226, 240)
TEXT_DIM      = (140, 147, 170)
ACCENT        = (86, 156, 255)      # byte-blue
GOLD          = (255, 200, 80)
GREEN         = (86, 220, 130)
RED           = (240, 90, 90)
ORANGE        = (255, 150, 70)
PURPLE        = (190, 120, 255)
CYAN          = (90, 220, 220)

# editor syntax colors
SYN_DEFAULT   = (222, 226, 240)
SYN_KEYWORD   = (255, 130, 160)
SYN_STRING    = (170, 220, 120)
SYN_COMMENT   = (110, 118, 140)
SYN_VARIABLE  = (120, 190, 255)
SYN_NUMBER    = (255, 190, 110)
SYN_FUNC      = (240, 220, 130)
SYN_TAG       = (190, 120, 255)

# world palettes
GRASS_HEALED  = [(64, 130, 74), (58, 122, 68), (72, 140, 82), (60, 126, 70)]
GRASS_CORRUPT = [(58, 58, 66), (50, 50, 58), (66, 66, 76), (44, 44, 52)]
PATH_HEALED   = (168, 144, 100)
PATH_CORRUPT  = (92, 88, 96)

_fonts: dict = {}


def font(size: int, mono: bool = False, bold: bool = False) -> pygame.font.Font:
    key = (size, mono, bold)
    if key not in _fonts:
        name = "consolas,couriernew,monospace" if mono else "segoeui,verdana,arial"
        _fonts[key] = pygame.font.SysFont(name, size, bold=bold)
    return _fonts[key]
