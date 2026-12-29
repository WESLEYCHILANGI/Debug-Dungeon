import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pygame  # noqa: E402
import pytest  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def pygame_session():
    pygame.init()
    pygame.display.set_mode((1280, 720))
    yield
    pygame.quit()


class FakeAudio:
    muted = True

    def play(self, name):
        pass

    def toggle_mute(self):
        return True


class FakeGame:
    """Minimal Game double: real save (temp path), real sandbox, scene stack."""

    def __init__(self, tmp_path):
        from debugdungeon.save import SaveData
        from debugdungeon.sandbox import PhpSandbox
        from debugdungeon.tutorial import Tutorial

        self.save = SaveData(path=tmp_path / "save.json")
        self.sandbox = PhpSandbox()
        self.audio = FakeAudio()
        self.tutorial = Tutorial(self)
        self.stack = []
        self.running = True

    @property
    def scene(self):
        return self.stack[-1] if self.stack else None

    def push(self, scene):
        self.stack.append(scene)
        scene.on_enter()

    def pop(self):
        if self.stack:
            self.stack.pop()
        if self.scene:
            self.scene.on_enter()

    def replace(self, scene):
        self.stack = [scene]
        scene.on_enter()

    def quit(self):
        self.running = False


@pytest.fixture
def game(tmp_path):
    return FakeGame(tmp_path)
