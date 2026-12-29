"""End-to-end headless gameplay: boot scenes, fix a real level, tutorial flow."""

import time

import pygame

from debugdungeon.content import zone_levels


def _pump(scene, seconds=0.05, steps=3):
    for _ in range(steps):
        scene.update(seconds)


def _draw(scene):
    surf = pygame.display.get_surface()
    scene.draw(surf)


def _wait_run(editor_scene, timeout=15.0):
    """Pump the editor until its background sandbox thread completes."""
    deadline = time.time() + timeout
    while editor_scene._thread is not None and time.time() < deadline:
        editor_scene.update(0.02)
        time.sleep(0.02)
    assert editor_scene._thread is None, "sandbox run never finished"


def test_title_scene_draws(game):
    from debugdungeon.scenes.title import TitleScene
    sc = TitleScene(game)
    _pump(sc)
    _draw(sc)


def test_zonemap_draws_and_locks(game):
    from debugdungeon.scenes.zonemap import ZoneMapScene
    sc = ZoneMapScene(game)
    _pump(sc)
    _draw(sc)
    # zone 2 locked at fresh start: entering must not change scene
    game.replace(sc)
    sc._enter(2)
    assert game.scene is sc


def test_world_scene_movement_and_heal(game):
    from debugdungeon.scenes.world import WorldScene
    w = WorldScene(game, 1)
    game.replace(w)
    x0 = w.px
    # simulate holding D via key state is awkward headless; move directly
    w.px += 50
    _pump(w)
    _draw(w)
    assert w.px == x0 + 50
    # heal animation kicks in when a level is fixed
    lv = zone_levels(1)[0]
    game.save.record_success(lv, assisted=False)
    w.on_level_fixed(lv.id)
    assert w.nodes[0]["heal_t"] is not None
    _pump(w)
    _draw(w)


def test_editor_full_fix_cycle(game):
    """The core loop: open broken level, run (fail), paste solution, run (pass)."""
    from debugdungeon.scenes.editor import EditorScene
    from debugdungeon.scenes.world import WorldScene

    w = WorldScene(game, 1)
    game.replace(w)
    lv = zone_levels(1)[0]
    ed = EditorScene(game, lv, w)
    game.push(ed)

    # 1) run the broken starter -> must fail with a ParseError in console
    ed._start_run()
    _wait_run(ed)
    assert ed.result is not None and not ed.result.passed
    assert ed.result.error is not None
    assert game.save.level_state(lv.id)["attempts"] == 1
    _draw(ed)

    # 2) fix it with the solution -> must pass, heal the world, close editor
    ed.editor.set_text(lv.solution)
    ed._start_run()
    _wait_run(ed)
    assert ed.result.passed
    assert game.save.is_fixed(lv.id)
    assert w.nodes[0]["heal_t"] is not None
    _draw(ed)
    # success banner auto-closes back to the world
    ed.update(3.0)
    assert game.scene is w


def test_editor_hint_ladder_and_reveal(game):
    from debugdungeon.scenes.editor import EditorScene
    from debugdungeon.scenes.world import WorldScene
    w = WorldScene(game, 1)
    game.replace(w)
    lv = zone_levels(1)[0]
    ed = EditorScene(game, lv, w)
    game.push(ed)

    for _ in range(len(lv.hints)):
        ed._hint()
    assert not ed.assisted
    ed._hint()   # "press again to reveal" warning
    assert not ed.assisted
    ed._hint()   # reveal
    assert ed.assisted
    assert ed.editor.text() == lv.solution

    ed._start_run()
    _wait_run(ed)
    assert ed.result.passed
    assert game.save.level_state(lv.id)["status"] == "assisted"


def test_oracle_scene_flow(game):
    from debugdungeon.scenes.oracle import OracleScene
    from debugdungeon.scenes.world import WorldScene
    oracle = next(lv for lv in zone_levels(1) if lv.type == "oracle")
    w = WorldScene(game, 1)
    game.replace(w)
    sc = OracleScene(game, oracle, w)
    game.push(sc)
    _draw(sc)

    # wrong pick is recorded, scene stays
    wrong = (oracle.correct + 1) % len(oracle.choices)
    sc._pick(wrong)
    assert wrong in sc.chosen and sc.state == "asking"

    # correct pick runs the code for real and succeeds
    sc._pick(oracle.correct)
    deadline = time.time() + 15
    while sc._thread is not None and time.time() < deadline:
        sc.update(0.02)
        time.sleep(0.02)
    assert sc.state == "done"
    assert game.save.is_fixed(oracle.id)
    _draw(sc)


def test_tutorial_advances_through_full_flow(game):
    from debugdungeon.tutorial import STEPS
    t = game.tutorial
    assert t.active and t.step[0] == "welcome"
    # click-through the welcome
    consumed = t.handle_event(
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN), "world")
    assert consumed and t.step[0] == "move"
    t.notify("moved")
    assert t.step[0] == "approach"
    t.notify("near_node")
    assert t.step[0] == "inspect"
    t.notify("opened_editor")
    assert t.step[0] == "goal"
    t.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN), "editor")
    t.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN), "editor")
    assert t.step[0] == "run"
    t.notify("ran")
    assert t.step[0] == "console"
    t.notify("passed")
    assert t.step[0] == "done"
    t.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN), "world")
    assert not t.active
    assert game.save.data["tutorial_done"] is True
    # events for the wrong context are ignored gracefully
    t.notify("moved")


def test_tutorial_skipped_for_returning_players(tmp_path):
    from tests.conftest import FakeGame
    g = FakeGame(tmp_path)
    g.save.data["tutorial_done"] = True
    g.save.save()
    from debugdungeon.tutorial import Tutorial
    t = Tutorial(g)
    assert not t.active


def test_victory_scene_draws(game):
    from debugdungeon.scenes.victory import VictoryScene
    sc = VictoryScene(game)
    _pump(sc, 0.4)
    _draw(sc)
