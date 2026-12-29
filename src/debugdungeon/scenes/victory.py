"""End-of-game celebration: Serverland is whole again."""

from __future__ import annotations

import math

import pygame

from ..constants import (ACCENT, BG_DARK, GOLD, GREEN, HEIGHT, TEXT, TEXT_DIM,
                         WIDTH, font)
from ..content import badges_earned
from ..sprites import byte_sprite
from ..ui import Particles
from .base import Scene


class VictoryScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.t = 0.0
        self.particles = Particles()
        game.audio.play("portal")

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_SPACE):
            from .zonemap import ZoneMapScene
            self.game.replace(ZoneMapScene(self.game))

    def update(self, dt):
        self.t += dt
        self.particles.update(dt)
        if int(self.t * 3) != int((self.t - dt) * 3):
            import random
            self.particles.burst(random.randint(100, WIDTH - 100),
                                 random.randint(100, HEIGHT - 200),
                                 chars="✓★+", count=10)

    def draw(self, screen):
        screen.fill(BG_DARK)
        t1 = font(56, bold=True).render("SERVERLAND IS WHOLE AGAIN", True, GREEN)
        screen.blit(t1, t1.get_rect(center=(WIDTH // 2, 160)))
        t2 = font(22).render("The Great Parse Error has been refactored out of existence.", True, TEXT)
        screen.blit(t2, t2.get_rect(center=(WIDTH // 2, 220)))

        byte = byte_sprite(int(self.t * 4) % 2)
        big = pygame.transform.scale(byte, (byte.get_width() * 2, byte.get_height() * 2))
        bob = math.sin(self.t * 3) * 10
        screen.blit(big, big.get_rect(center=(WIDTH // 2, 340 + bob)))

        badges = badges_earned(self.game.save)
        t3 = font(20, bold=True).render("BADGES EARNED", True, GOLD)
        screen.blit(t3, t3.get_rect(center=(WIDTH // 2, 450)))
        y = 486
        for b in badges:
            surf = font(18).render("★ " + b, True, ACCENT)
            screen.blit(surf, surf.get_rect(center=(WIDTH // 2, y)))
            y += 28
        t4 = font(17).render(
            f"Final score: {self.game.save.xp} XP, {self.game.save.coins} coins. "
            "You are, officially, a PHP developer.", True, TEXT_DIM)
        screen.blit(t4, t4.get_rect(center=(WIDTH // 2, y + 20)))
        t5 = font(15).render("Enter = back to the world map (replay anything you like)", True, TEXT_DIM)
        screen.blit(t5, t5.get_rect(center=(WIDTH // 2, HEIGHT - 46)))
        self.particles.draw(screen)
