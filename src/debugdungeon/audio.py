"""Tiny synthesized sound effects — no audio files needed.

Square/triangle tones generated with the stdlib array module. Everything is
wrapped in try/except: if the mixer can't initialise, the game stays silent
but fully playable.
"""

from __future__ import annotations

import array
import math

import pygame

SAMPLE_RATE = 22050


def _tone(freq: float, ms: int, vol: float = 0.25, shape: str = "square") -> array.array:
    n = int(SAMPLE_RATE * ms / 1000)
    buf = array.array("h", [0] * n)
    period = SAMPLE_RATE / max(freq, 1.0)
    amp = int(32767 * vol)
    for i in range(n):
        ph = (i / period) % 1.0
        if shape == "square":
            v = amp if ph < 0.5 else -amp
        elif shape == "tri":
            v = int(amp * (4 * abs(ph - 0.5) - 1))
        else:  # sine
            v = int(amp * math.sin(2 * math.pi * ph))
        # linear fade-out to avoid clicks
        fade = min(1.0, (n - i) / (0.15 * n + 1))
        buf[i] = int(v * fade)
    return buf


def _seq(*tones: array.array) -> pygame.mixer.Sound:
    joined = array.array("h")
    for t in tones:
        joined.extend(t)
    return pygame.mixer.Sound(buffer=joined.tobytes())


class Audio:
    def __init__(self, muted: bool = False):
        self.ok = False
        self.muted = muted
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 512)
            pygame.mixer.init(SAMPLE_RATE, -16, 1, 512)
            self.sounds = {
                "blip":    _seq(_tone(880, 25, 0.08)),
                "select":  _seq(_tone(660, 40, 0.15), _tone(880, 60, 0.15)),
                "run":     _seq(_tone(440, 50, 0.12, "tri"), _tone(550, 60, 0.12, "tri")),
                "success": _seq(_tone(523, 70, 0.2), _tone(659, 70, 0.2), _tone(784, 90, 0.2), _tone(1046, 160, 0.22)),
                "fail":    _seq(_tone(220, 90, 0.2, "tri"), _tone(160, 160, 0.2, "tri")),
                "combo":   _seq(_tone(784, 60, 0.18), _tone(988, 60, 0.18), _tone(1175, 100, 0.2)),
                "portal":  _seq(_tone(392, 80, 0.15, "sine"), _tone(523, 80, 0.15, "sine"), _tone(659, 120, 0.18, "sine")),
                "hint":    _seq(_tone(587, 60, 0.14, "sine"), _tone(494, 90, 0.14, "sine")),
                "boss":    _seq(_tone(196, 140, 0.22, "tri"), _tone(185, 140, 0.22, "tri"), _tone(165, 220, 0.24, "tri")),
            }
            self.ok = True
        except Exception:
            self.ok = False

    def play(self, name: str) -> None:
        if self.ok and not self.muted:
            snd = self.sounds.get(name)
            if snd:
                try:
                    snd.play()
                except Exception:
                    pass

    def toggle_mute(self) -> bool:
        self.muted = not self.muted
        return self.muted
