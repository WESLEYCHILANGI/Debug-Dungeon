"""Tests for save/progression, content integrity, highlighting, editor widget."""

import pygame

from debugdungeon.content import MONSTERS, ZONES, get_level, load_levels, zone_levels
from debugdungeon.highlight import highlight_all, highlight_line
from debugdungeon.save import SaveData


# ---- content integrity -------------------------------------------------------

def test_all_zones_have_levels():
    for z in ZONES:
        assert len(zone_levels(z.num)) > 0, f"zone {z.num} empty"


def test_level_ids_unique_and_sorted():
    levels = load_levels()
    ids = [lv.id for lv in levels]
    assert len(ids) == len(set(ids))
    assert len(levels) >= 90
    # sorted by (zone, order)
    keys = [(lv.zone, lv.order) for lv in levels]
    assert keys == sorted(keys)


def test_monsters_referenced_exist():
    for lv in load_levels():
        assert lv.monster in MONSTERS, f"{lv.id}: unknown monster {lv.monster}"


def test_oracle_levels_have_valid_choices():
    for lv in load_levels():
        if lv.type == "oracle":
            assert 0 <= lv.correct < len(lv.choices), lv.id
        else:
            assert lv.tests, f"{lv.id} has no tests"
            assert lv.hints, f"{lv.id} has no hints"


# ---- save / progression ------------------------------------------------------

def test_save_roundtrip(tmp_path):
    s = SaveData(path=tmp_path / "s.json")
    lv = load_levels()[0]
    s.record_attempt(lv.id)
    summary = s.record_success(lv, assisted=False)
    assert summary["first_time"] and summary["xp"] > 0
    assert s.is_fixed(lv.id)

    s2 = SaveData(path=tmp_path / "s.json")
    assert s2.is_fixed(lv.id)
    assert s2.xp == s.xp


def test_combo_grows_on_first_try_and_replay_pays_less(tmp_path):
    s = SaveData(path=tmp_path / "s.json")
    lv1, lv2 = load_levels()[0], load_levels()[1]
    s.record_attempt(lv1.id)
    r1 = s.record_success(lv1, assisted=False)
    assert r1["combo"] == 1
    s.record_attempt(lv2.id)
    r2 = s.record_success(lv2, assisted=False)
    assert r2["combo"] == 2
    # replay pays a trickle
    r3 = s.record_success(lv1, assisted=False)
    assert not r3["first_time"]
    assert r3["xp"] < r1["xp"]


def test_assisted_pays_half(tmp_path):
    s = SaveData(path=tmp_path / "s.json")
    lv = load_levels()[0]
    s.record_attempt(lv.id)
    r = s.record_success(lv, assisted=True)
    assert r["assisted"]
    assert r["xp"] <= lv.xp // 2 + 1
    assert s.level_state(lv.id)["status"] == "assisted"


def test_corrupt_save_recovers(tmp_path):
    p = tmp_path / "s.json"
    p.write_text("{not valid json", encoding="utf-8")
    s = SaveData(path=p)
    assert s.xp == 0  # fell back to defaults without crashing


def test_zone_unlock_requires_previous_complete(tmp_path):
    from debugdungeon.content import zone_unlocked
    s = SaveData(path=tmp_path / "s.json")
    assert zone_unlocked(1, s)
    assert not zone_unlocked(2, s)
    for lv in zone_levels(1):
        s.record_success(lv, assisted=False)
    assert zone_unlocked(2, s)
    assert not zone_unlocked(3, s)


# ---- syntax highlighting -----------------------------------------------------

def test_highlight_reassembles_exactly():
    for lv in load_levels()[:30]:
        lines = lv.code.split("\n")
        for line, spans in zip(lines, highlight_all(lines)):
            assert "".join(t for t, _ in spans) == line


def test_block_comment_state_carries_across_lines():
    lines = ["<?php", "/* start", "still inside", "end */ echo 1;"]
    hl = highlight_all(lines)
    from debugdungeon.constants import SYN_COMMENT
    assert all(c == SYN_COMMENT for _, c in hl[2])          # fully commented
    assert any(c != SYN_COMMENT for _, c in hl[3])          # code resumes


def test_highlight_string_with_escapes():
    spans, in_block = highlight_line('echo "it\\"s";', False)
    assert not in_block
    assert "".join(t for t, _ in spans) == 'echo "it\\"s";'


# ---- editor widget -----------------------------------------------------------

def _editor(text="<?php\necho 1;"):
    from debugdungeon.scenes.editor import CodeEditor
    return CodeEditor(pygame.Rect(0, 0, 700, 500), text)


def _key(ed, key, mod=0, text=None):
    ed.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod))
    if text:
        ed.handle_event(pygame.event.Event(pygame.TEXTINPUT, text=text))


def test_editor_typing_and_text():
    ed = _editor("")
    for ch in "echo":
        ed.handle_event(pygame.event.Event(pygame.TEXTINPUT, text=ch))
    assert ed.text() == "echo"
    assert ed.col == 4


def test_editor_enter_auto_indents():
    ed = _editor("if (true) {")
    ed.row, ed.col = 0, len("if (true) {")
    _key(ed, pygame.K_RETURN)
    assert ed.lines[1] == "    "  # +4 after {
    assert ed.col == 4


def test_editor_backspace_joins_lines():
    ed = _editor("ab\ncd")
    ed.row, ed.col = 1, 0
    _key(ed, pygame.K_BACKSPACE)
    assert ed.text() == "abcd"
    assert (ed.row, ed.col) == (0, 2)


def test_editor_undo_restores():
    ed = _editor("hello")
    ed.row, ed.col = 0, 5
    ed.handle_event(pygame.event.Event(pygame.TEXTINPUT, text="X"))
    assert ed.text() == "helloX"
    _key(ed, pygame.K_z, mod=pygame.KMOD_CTRL)
    assert ed.text() == "hello"


def test_editor_ctrl_enter_requests_run():
    ed = _editor()
    r = ed.handle_event(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_RETURN, mod=pygame.KMOD_CTRL))
    assert r == "run"


def test_editor_click_places_cursor():
    ed = _editor("first line\nsecond")
    line_h = ed.line_h
    ed.handle_event(pygame.event.Event(
        pygame.MOUSEBUTTONDOWN, button=1,
        pos=(ed.rect.x + ed.gutter + 8 + 3 * ed.ch_w, ed.rect.y + 8 + line_h)))
    assert ed.row == 1
    assert ed.col == 3


def test_editor_draw_smoke():
    ed = _editor("<?php\n// comment\necho \"hi\";\n$x = 5;")
    surf = pygame.Surface((800, 600))
    ed.draw(surf, error_line=3)  # must not raise
