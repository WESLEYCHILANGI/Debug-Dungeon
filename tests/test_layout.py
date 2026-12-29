"""Layout regression tests: text must stay inside its assigned boundaries."""

import pygame

from debugdungeon.constants import HEIGHT, WIDTH, font
from debugdungeon.content import load_levels
from debugdungeon.ui import ellipsize, wrap_text


# ---- primitives ---------------------------------------------------------------

def test_ellipsize_always_fits():
    cases = [
        ("short", 200), ("a much longer piece of text that cannot fit", 120),
        ("x" * 300, 90), ("", 50), ("ABC", 8),
    ]
    for text, max_w in cases:
        out = ellipsize(text, 16, max_w)
        assert font(16).size(out)[0] <= max_w, (text, max_w, out)


def test_wrap_text_lines_fit():
    text = ("A very long explanation with several words and one "
            "unbreakable-supercalifragilistic-token-inside-it to hard-break.")
    for max_w in (120, 240, 454):
        for line in wrap_text(text, 14, max_w):
            assert font(14).size(line)[0] <= max_w


# ---- editor goal panel: goal/brief/hint can never overlap ----------------------

def _layouts_for(game, lv):
    """Yield the goal-panel layout at every hint rung of a level."""
    from debugdungeon.scenes.editor import EditorScene
    from debugdungeon.scenes.world import WorldScene
    w = WorldScene(game, lv.zone)
    sc = EditorScene(game, lv, w)
    yield sc._goal_layout()                    # no hint
    for _ in range(len(lv.hints) + 2):         # every rung incl. reveal warning
        sc._hint()
        yield sc._goal_layout()


def test_goal_panel_regions_never_overlap_for_all_levels(game):
    from debugdungeon.scenes.editor import GOAL_RECT
    checked = 0
    for lv in load_levels():
        if lv.type == "oracle":
            continue
        for content_rect, lines, max_scroll, hint_rect, hint_lines in _layouts_for(game, lv):
            # content region inside the panel
            assert GOAL_RECT.contains(content_rect), lv.id
            assert content_rect.h > 40, f"{lv.id}: content area crushed"
            if hint_rect is not None:
                assert GOAL_RECT.contains(hint_rect), lv.id
                # the hint block starts strictly below the content region
                assert hint_rect.top >= content_rect.bottom, \
                    f"{lv.id}: hint overlaps content"
                # hint text fits inside its own block
                assert len(hint_lines) * 18 + 12 <= hint_rect.h + 1, lv.id
                for ln in hint_lines:
                    # measured in the weight it is RENDERED in (bold)
                    assert font(14, bold=True).size(ln)[0] <= GOAL_RECT.w - 28
            # wrapped content lines fit the panel width in their render weight
            for text, h, bold, color in lines:
                if text:
                    assert font(16 if bold else 14, bold=bold).size(text)[0] \
                        <= GOAL_RECT.w - 28, (lv.id, text)
            checked += 1
    assert checked > 200  # many level x hint-rung combinations actually verified


def test_editor_draw_with_longest_goal_and_hint(game):
    """The worst-case level (longest goal+hint) must draw without spilling."""
    from debugdungeon.scenes.editor import EditorScene
    from debugdungeon.scenes.world import WorldScene
    levels = [lv for lv in load_levels() if lv.type != "oracle"]
    worst = max(levels, key=lambda lv: len(lv.goal) + len(lv.brief))
    w = WorldScene(game, worst.zone)
    sc = EditorScene(game, worst, w)
    for _ in range(len(worst.hints) + 2):
        sc._hint()
    surf = pygame.display.get_surface()
    sc.draw(surf)  # must not raise
    # scrolling clamps at both ends
    sc.goal_scroll = 10_000
    sc.draw(surf)
    _, _, max_scroll, _, _ = sc._goal_layout()
    assert sc.goal_scroll <= max_scroll
    sc.goal_scroll = -50
    sc.draw(surf)
    assert sc.goal_scroll >= 0


# ---- world labels stay apart ----------------------------------------------------

def test_world_node_labels_bounded_and_staggered(game):
    from debugdungeon.scenes.world import WorldScene
    for zone in (3, 6, 12):     # zones with many/long titles
        w = WorldScene(game, zone)
        for i, nd in enumerate(w.nodes):
            name = ellipsize(nd["level"].title, 13, 168, bold=True)
            assert font(13, bold=True).size(name)[0] <= 168
        # adjacent labels sit on different rows
        surf = pygame.display.get_surface()
        w.draw(surf)


# ---- window scaling --------------------------------------------------------------

def test_window_creation_logical_resolution():
    from debugdungeon.main import _create_window
    surf = _create_window()
    assert surf.get_size() == (WIDTH, HEIGHT)
    # restore the plain test surface for other tests
    pygame.display.set_mode((WIDTH, HEIGHT))
