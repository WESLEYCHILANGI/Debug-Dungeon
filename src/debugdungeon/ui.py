"""Small UI toolkit: panels, buttons, text wrapping, particles."""

from __future__ import annotations

import random

import pygame

from .constants import (ACCENT, BG_PANEL, BG_PANEL_LT, BORDER, GREEN, TEXT,
                        TEXT_DIM, font)


def draw_panel(screen, rect, color=BG_PANEL, border=BORDER, radius=8, border_w=2):
    pygame.draw.rect(screen, color, rect, border_radius=radius)
    pygame.draw.rect(screen, border, rect, border_w, border_radius=radius)


def draw_text(screen, text, pos, size=18, color=TEXT, mono=False, bold=False, center=False):
    surf = font(size, mono=mono, bold=bold).render(text, True, color)
    r = surf.get_rect()
    if center:
        r.center = pos
    else:
        r.topleft = pos
    screen.blit(surf, r)
    return r


def ellipsize(text: str, size: int, max_w: int, mono=False, bold=False) -> str:
    """Truncate text with … so it always fits within max_w pixels."""
    f = font(size, mono=mono, bold=bold)
    if f.size(text)[0] <= max_w:
        return text
    while text and f.size(text + "…")[0] > max_w:
        text = text[:-1]
    return (text + "…") if (text or f.size("…")[0] <= max_w) else ""


def wrap_text(text: str, size: int, max_w: int, mono=False, bold=False) -> list[str]:
    """Word-wrap measured with the SAME font weight the caller will render in
    (bold is ~13% wider than regular — measuring regular and rendering bold
    is how text escapes its panel)."""
    f = font(size, mono=mono, bold=bold)
    out: list[str] = []
    for raw in text.split("\n"):
        if not raw:
            out.append("")
            continue
        words = raw.split(" ")
        line = ""
        for w in words:
            trial = (line + " " + w).strip()
            if f.size(trial)[0] <= max_w:
                line = trial
            else:
                if line:
                    out.append(line)
                # hard-break overlong single words; the proportional first
                # guess can overshoot on wide glyphs, so shrink until it fits
                while f.size(w)[0] > max_w and len(w) > 1:
                    cut = max(1, int(len(w) * max_w / max(1, f.size(w)[0])))
                    while cut > 1 and f.size(w[:cut])[0] > max_w:
                        cut -= 1
                    out.append(w[:cut])
                    w = w[cut:]
                line = w
        out.append(line)
    return out


class Button:
    def __init__(self, rect, label, hotkey_label="", color=ACCENT):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.hotkey_label = hotkey_label
        self.color = color
        self.hover = False
        self.enabled = True

    def handle(self, event) -> bool:
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

    def draw(self, screen):
        base = BG_PANEL_LT if self.enabled else (28, 30, 42)
        if self.hover and self.enabled:
            base = tuple(min(255, c + 18) for c in base)
        pygame.draw.rect(screen, base, self.rect, border_radius=6)
        pygame.draw.rect(screen, self.color if self.enabled else BORDER, self.rect, 2, border_radius=6)
        col = TEXT if self.enabled else TEXT_DIM
        label = font(17, bold=True).render(self.label, True, col)
        screen.blit(label, label.get_rect(center=(self.rect.centerx, self.rect.centery - (7 if self.hotkey_label else 0))))
        if self.hotkey_label:
            hk = font(12).render(self.hotkey_label, True, TEXT_DIM)
            screen.blit(hk, hk.get_rect(center=(self.rect.centerx, self.rect.centery + 11)))


class Particles:
    """Floating glyph burst used for success celebrations."""

    def __init__(self):
        self.items: list[dict] = []

    def burst(self, x, y, chars="+✓*", color=GREEN, count=26):
        for _ in range(count):
            self.items.append({
                "x": x, "y": y,
                "vx": random.uniform(-130, 130),
                "vy": random.uniform(-260, -60),
                "life": random.uniform(0.7, 1.4),
                "age": 0.0,
                "ch": random.choice(chars),
                "col": color,
                "size": random.choice((16, 20, 26)),
            })

    def update(self, dt):
        for p in self.items:
            p["age"] += dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += 420 * dt
        self.items = [p for p in self.items if p["age"] < p["life"]]

    def draw(self, screen):
        for p in self.items:
            alpha = max(0, 255 - int(255 * p["age"] / p["life"]))
            surf = font(p["size"], bold=True).render(p["ch"], True, p["col"])
            surf.set_alpha(alpha)
            screen.blit(surf, (p["x"], p["y"]))
