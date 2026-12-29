"""The Code Lens: in-game PHP editor, console, hint ladder, test runner."""

from __future__ import annotations

import threading

import pygame

from ..constants import (ACCENT, BG_DARK, BG_PANEL, BG_PANEL_LT, BORDER, CYAN,
                         GOLD, GREEN, HEIGHT, ORANGE, RED, TEXT, TEXT_DIM,
                         WIDTH, font)
from ..content import MONSTERS
from ..highlight import highlight_all
from ..sprites import monster_sprite
from ..ui import Button, Particles, draw_panel, ellipsize, wrap_text
from .base import Scene, draw_hud

EDITOR_RECT = pygame.Rect(16, 100, 750, 556)
GOAL_RECT = pygame.Rect(782, 100, 482, 240)
CONSOLE_RECT = pygame.Rect(782, 352, 482, 246)
BTN_Y = 610


def gloss(error: dict | None) -> str | None:
    """Byte's plain-language translation of a PHP error."""
    if not error:
        return None
    msg = error.get("message", "")
    cls = error.get("class", "")
    checks = [
        ("Maximum execution time", "A Loopwyrm! The script never finished — does your loop's condition ever become false?"),
        ("unexpected end of file", "PHP reached the end while still waiting for something — a missing closing quote, bracket or brace, maybe?"),
        ("unexpected token \";\"", "PHP hit a ; it didn't expect — is something incomplete just before it?"),
        ("unexpected token", "PHP got confused right here. Check the line above too — a missing ; or quote there often breaks the NEXT line."),
        ("syntax error", "PHP couldn't even read this. Look for missing semicolons, quotes or braces near the named line."),
        ("Undefined variable", "You're using a variable that was never given a value. Typo in the name? Variables are case-sensitive!"),
        ("Undefined constant", "PHP saw a bare word it doesn't know. Did you forget the $ or quotes?"),
        ("Call to undefined function", "PHP doesn't know that function. Check the spelling character by character."),
        ("Call to undefined method", "That object has no such method. Check the spelling and the class definition."),
        ("Undefined array key", "You asked the array for a key it doesn't have. Remember: arrays start at 0!"),
        ("Cannot redeclare", "The same function is defined twice — remove or rename one."),
        ("Division by zero", "Something got divided by zero. Guard against empty input!"),
        ("Too few arguments", "The function was called with fewer arguments than it requires."),
        ("must be of type", "Type mismatch: the value passed doesn't match the declared type."),
        ("Unsupported operand", "You combined two values whose types don't work with that operator (adding an array to a number?)."),
        ("EarlyExit", "The script called exit/die before finishing — remove it and let the code run through."),
    ]
    for needle, g in checks:
        if needle in msg or needle in cls:
            return g
    if cls in ("TypeError", "ValueError"):
        return "A value of the wrong kind reached a function. Trace where it came from."
    if "Exception" in cls or cls == "Error":
        return "An exception escaped uncaught. Should something be wrapped in try/catch?"
    return None


class CodeEditor:
    """A pragmatic embedded text editor: cursor, mouse, scroll, undo, highlight."""

    def __init__(self, rect: pygame.Rect, text: str):
        self.rect = rect
        self.font = font(17, mono=True)
        self.ch_w = self.font.size("M")[0]
        self.line_h = self.font.get_height() + 4
        self.gutter = 46
        self.set_text(text)
        self.blink = 0.0
        self.focus = True
        self._surf_cache: dict = {}

    # ---- text state ----------------------------------------------------------
    def set_text(self, text: str):
        self.lines = text.replace("\r\n", "\n").split("\n") or [""]
        self.row, self.col = 0, 0
        self.want_col = 0
        self.scroll = 0
        self.off_x = 0
        self.undo_stack: list = []
        self._dirty = True

    def text(self) -> str:
        return "\n".join(self.lines)

    def _snapshot(self):
        snap = (list(self.lines), self.row, self.col)
        if not self.undo_stack or self.undo_stack[-1][0] != snap[0]:
            self.undo_stack.append(snap)
            if len(self.undo_stack) > 200:
                self.undo_stack.pop(0)

    def undo(self):
        if self.undo_stack:
            self.lines, self.row, self.col = self.undo_stack.pop()
            self.lines = list(self.lines)
            self._clamp()
            self._dirty = True

    # ---- helpers --------------------------------------------------------------
    def _clamp(self):
        self.row = max(0, min(self.row, len(self.lines) - 1))
        self.col = max(0, min(self.col, len(self.lines[self.row])))

    def visible_rows(self) -> int:
        return (self.rect.h - 16) // self.line_h

    def _follow_cursor(self):
        vis = self.visible_rows()
        if self.row < self.scroll:
            self.scroll = self.row
        elif self.row >= self.scroll + vis:
            self.scroll = self.row - vis + 1
        cx = self.gutter + 8 + self.col * self.ch_w - self.off_x
        if cx > self.rect.w - 30:
            self.off_x = self.gutter + 8 + self.col * self.ch_w - (self.rect.w - 30)
        elif cx < self.gutter + 8:
            self.off_x = max(0, self.col * self.ch_w - 20)

    # ---- events ----------------------------------------------------------------
    def handle_event(self, e) -> str | None:
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if self.rect.collidepoint(e.pos):
                self.focus = True
                y = (e.pos[1] - self.rect.y - 8) // self.line_h + self.scroll
                self.row = max(0, min(y, len(self.lines) - 1))
                x = e.pos[0] - self.rect.x - self.gutter - 8 + self.off_x
                self.col = max(0, min(round(x / self.ch_w), len(self.lines[self.row])))
                self.want_col = self.col
                self.blink = 0
            else:
                self.focus = False
        elif e.type == pygame.MOUSEWHEEL:
            mx, my = pygame.mouse.get_pos()
            if self.rect.collidepoint((mx, my)):
                self.scroll = max(0, min(self.scroll - e.y * 3,
                                         max(0, len(self.lines) - self.visible_rows())))
        elif e.type == pygame.TEXTINPUT and self.focus:
            self._snapshot()
            ln = self.lines[self.row]
            self.lines[self.row] = ln[:self.col] + e.text + ln[self.col:]
            self.col += len(e.text)
            self.want_col = self.col
            self._dirty = True
            self.blink = 0
            self._follow_cursor()
            return "typed"
        elif e.type == pygame.KEYDOWN and self.focus:
            return self._key(e)
        return None

    def _key(self, e) -> str | None:
        ctrl = e.mod & pygame.KMOD_CTRL
        k = e.key
        if ctrl and k == pygame.K_RETURN:
            return "run"
        if ctrl and k == pygame.K_z:
            self.undo()
            return "typed"
        if k == pygame.K_RETURN:
            self._snapshot()
            ln = self.lines[self.row]
            indent = len(ln) - len(ln.lstrip(" "))
            before, after = ln[:self.col], ln[self.col:]
            extra = 4 if before.rstrip().endswith("{") else 0
            self.lines[self.row] = before
            self.lines.insert(self.row + 1, " " * (indent + extra) + after.lstrip(" ") if after.strip() else " " * (indent + extra) + after)
            self.row += 1
            self.col = indent + extra
            self.want_col = self.col
        elif k == pygame.K_BACKSPACE:
            self._snapshot()
            if self.col > 0:
                ln = self.lines[self.row]
                self.lines[self.row] = ln[:self.col - 1] + ln[self.col:]
                self.col -= 1
            elif self.row > 0:
                prev = self.lines[self.row - 1]
                self.col = len(prev)
                self.lines[self.row - 1] = prev + self.lines[self.row]
                self.lines.pop(self.row)
                self.row -= 1
            self.want_col = self.col
        elif k == pygame.K_DELETE:
            self._snapshot()
            ln = self.lines[self.row]
            if self.col < len(ln):
                self.lines[self.row] = ln[:self.col] + ln[self.col + 1:]
            elif self.row < len(self.lines) - 1:
                self.lines[self.row] = ln + self.lines[self.row + 1]
                self.lines.pop(self.row + 1)
        elif k == pygame.K_TAB:
            self._snapshot()
            ln = self.lines[self.row]
            self.lines[self.row] = ln[:self.col] + "    " + ln[self.col:]
            self.col += 4
            self.want_col = self.col
        elif k == pygame.K_LEFT:
            if self.col > 0:
                self.col -= 1
            elif self.row > 0:
                self.row -= 1
                self.col = len(self.lines[self.row])
            self.want_col = self.col
        elif k == pygame.K_RIGHT:
            if self.col < len(self.lines[self.row]):
                self.col += 1
            elif self.row < len(self.lines) - 1:
                self.row += 1
                self.col = 0
            self.want_col = self.col
        elif k == pygame.K_UP:
            self.row = max(0, self.row - 1)
            self.col = min(self.want_col, len(self.lines[self.row]))
        elif k == pygame.K_DOWN:
            self.row = min(len(self.lines) - 1, self.row + 1)
            self.col = min(self.want_col, len(self.lines[self.row]))
        elif k == pygame.K_HOME:
            self.col = 0
            self.want_col = 0
        elif k == pygame.K_END:
            self.col = len(self.lines[self.row])
            self.want_col = self.col
        elif k == pygame.K_PAGEUP:
            self.row = max(0, self.row - self.visible_rows())
            self.col = min(self.want_col, len(self.lines[self.row]))
        elif k == pygame.K_PAGEDOWN:
            self.row = min(len(self.lines) - 1, self.row + self.visible_rows())
            self.col = min(self.want_col, len(self.lines[self.row]))
        else:
            return None
        self._dirty = True
        self.blink = 0
        self._follow_cursor()
        return "typed"

    # ---- drawing ----------------------------------------------------------------
    def update(self, dt):
        self.blink += dt

    def draw(self, screen, error_line: int | None = None):
        draw_panel(screen, self.rect, color=(18, 20, 32))
        if self._dirty:
            self._hl = highlight_all(self.lines)
            self._dirty = False
            if len(self._surf_cache) > 600:
                self._surf_cache.clear()

        clip = self.rect.inflate(-6, -10)
        screen.set_clip(clip)
        vis = self.visible_rows()
        for i in range(self.scroll, min(len(self.lines), self.scroll + vis + 1)):
            y = self.rect.y + 8 + (i - self.scroll) * self.line_h
            if error_line is not None and i == error_line - 1:
                pygame.draw.rect(screen, (70, 26, 32),
                                 (self.rect.x + 3, y - 2, self.rect.w - 6, self.line_h))
            elif i == self.row and self.focus:
                pygame.draw.rect(screen, (30, 34, 52),
                                 (self.rect.x + 3, y - 2, self.rect.w - 6, self.line_h))
            num = self.font.render(str(i + 1).rjust(3), True,
                                   RED if (error_line is not None and i == error_line - 1) else TEXT_DIM)
            screen.blit(num, (self.rect.x + 8, y))
            x = self.rect.x + self.gutter + 8 - self.off_x
            # render spans (cached by content + colors, so block-comment state is respected)
            spans = self._hl[i] if i < len(self._hl) else [(self.lines[i], TEXT)]
            ck = (self.lines[i], tuple(c for _, c in spans))
            cached = self._surf_cache.get(ck)
            if cached is None:
                w = max(1, sum(self.font.size(t)[0] for t, _ in spans))
                cached = pygame.Surface((w, self.line_h), pygame.SRCALPHA)
                sx = 0
                for t, color in spans:
                    if not t:
                        continue
                    surf = self.font.render(t, True, color)
                    cached.blit(surf, (sx, 0))
                    sx += surf.get_width()
                self._surf_cache[ck] = cached
            screen.blit(cached, (x, y))

        # gutter divider
        pygame.draw.line(screen, BORDER, (self.rect.x + self.gutter, self.rect.y + 4),
                         (self.rect.x + self.gutter, self.rect.bottom - 4))
        # cursor
        if self.focus and (self.blink % 1.0) < 0.6:
            cx = self.rect.x + self.gutter + 8 + self.col * self.ch_w - self.off_x
            cy = self.rect.y + 8 + (self.row - self.scroll) * self.line_h
            if self.rect.collidepoint(cx, cy + 4):
                pygame.draw.rect(screen, CYAN, (cx, cy, 2, self.line_h - 3))
        screen.set_clip(None)

        # scrollbar
        if len(self.lines) > vis:
            frac = vis / len(self.lines)
            bar_h = max(24, int(self.rect.h * frac))
            bar_y = self.rect.y + int((self.rect.h - bar_h) * self.scroll /
                                      max(1, len(self.lines) - vis))
            pygame.draw.rect(screen, BORDER, (self.rect.right - 8, bar_y, 5, bar_h), border_radius=3)


class EditorScene(Scene):
    def __init__(self, game, level, world):
        super().__init__(game)
        self.level = level
        self.world = world
        self.editor = CodeEditor(EDITOR_RECT, level.code)
        self.result = None
        self.running = False
        self._thread = None
        self._thread_result = None
        self.console: list[tuple[str, tuple]] = [
            ("Trunk Terminal ready. CTRL+ENTER to run the code.", TEXT_DIM)]
        self.console_scroll = 0
        self.goal_scroll = 0
        self.hint_idx = 0
        self.hint_text = ""
        self.assisted = False
        self.done_timer = None
        self.summary = None
        self.particles = Particles()
        self.t = 0.0
        self.error_line = None
        self.boss_flash = 2.2 if level.is_boss else 0.0

        bw = 112
        self.btn_run = Button((782, BTN_Y, bw, 48), "RUN", "Ctrl+Enter", GREEN)
        self.btn_hint = Button((782 + bw + 10, BTN_Y, bw, 48), "HINT", "Ctrl+H", CYAN)
        self.btn_reset = Button((782 + 2 * (bw + 10), BTN_Y, bw, 48), "RESET", "Ctrl+R", ORANGE)
        self.btn_back = Button((782 + 3 * (bw + 10), BTN_Y, bw, 48), "BACK", "Esc", TEXT_DIM)
        if level.is_boss:
            game.audio.play("boss")

    # ------------------------------------------------------------------ running
    def _start_run(self):
        if self.running or self.done_timer is not None:
            return
        self.running = True
        self.error_line = None
        self.console = [("» compiling reality...", TEXT_DIM)]
        self.game.audio.play("run")
        code = self.editor.text()

        def work():
            self._thread_result = self.game.sandbox.run(code, self.level.tests)

        self._thread = threading.Thread(target=work, daemon=True)
        self._thread.start()

    def _finish_run(self):
        res = self._thread_result
        self._thread = None
        self._thread_result = None
        self.running = False
        self.result = res
        self.game.tutorial.notify("ran")
        attempts = self.game.save.record_attempt(self.level.id)
        self._build_console(res)
        if res.passed:
            self._succeed()
        else:
            self.game.audio.play("fail")
            self.game.save.record_failure(self.level.id)
            if res.error and res.error.get("file") in ("player.php", ""):
                line = res.error.get("line") or 0
                if 1 <= line <= len(self.editor.lines):
                    self.error_line = line

    def _succeed(self):
        self.summary = self.game.save.record_success(self.level, self.assisted)
        self.game.audio.play("combo" if self.summary["combo"] >= 2 else "success")
        self.particles.burst(EDITOR_RECT.centerx, EDITOR_RECT.centery, count=40)
        self.done_timer = 2.4
        self.game.tutorial.notify("passed")
        self.world.on_level_fixed(self.level.id)

    def _build_console(self, res):
        out: list[tuple[str, tuple]] = []
        w = CONSOLE_RECT.w - 28
        if res.output:
            for ln in res.output.replace("\r\n", "\n").split("\n")[:60]:
                for wl in wrap_text(ln if ln else " ", 15, w, mono=True):
                    out.append((wl, TEXT))
        else:
            out.append(("(no output)", TEXT_DIM))
        for warn in res.warnings[:8]:
            for wl in wrap_text(f"⚠ Warning: {warn['message']} (line {warn['line']})", 15, w, mono=True):
                out.append((wl, GOLD))
        if res.error:
            e = res.error
            loc = f" (line {e['line']})" if e.get("line") else ""
            for wl in wrap_text(f"✗ {e['class']}: {e['message']}{loc}", 15, w, mono=True):
                out.append((wl, RED))
            g = gloss(e)
            if g:
                for wl in wrap_text("Byte: " + g, 15, w, mono=True):
                    out.append((wl, ACCENT))
        out.append(("─" * 40, BORDER))
        for t in res.tests:
            mark = "✓" if t["pass"] else "✗"
            col = GREEN if t["pass"] else RED
            for wl in wrap_text(f"{mark} {t['desc']}", 15, w, mono=True):
                out.append((wl, col))
            if not t["pass"] and not res.error:
                for wl in wrap_text(f"   expected: {t['expected']}", 15, w, mono=True):
                    out.append((wl, TEXT_DIM))
                for wl in wrap_text(f"   got:      {t['actual']}", 15, w, mono=True):
                    out.append((wl, TEXT_DIM))
        if res.tests:
            n, tot = res.tests_passed, res.tests_total
            if res.passed:
                out.append((f"ALL {tot} CHECKS PASSED ★", GREEN))
            else:
                out.append((f"{n}/{tot} checks passed", ORANGE))
                if tot > 1 and n == tot - 1:
                    out.append(("SO CLOSE — one check left!", GOLD))
        self.console = out
        self.console_scroll = 0

    # ------------------------------------------------------------------ hints
    def _hint(self):
        hints = self.level.hints
        if self.hint_idx < len(hints):
            self.hint_text = hints[self.hint_idx]
            self.hint_idx += 1
            self.game.save.record_hint(self.level.id)
            self.game.audio.play("hint")
        elif self.hint_idx == len(hints):
            self.hint_text = "Press H once more to REVEAL the solution (marks level assisted, half XP)."
            self.hint_idx += 1
            self.game.audio.play("hint")
        else:
            self.assisted = True
            self.editor.set_text(self.level.solution)
            self.hint_text = "Solution revealed. Read it line by line, then run it."
            self.game.save.record_hint(self.level.id)
            self.game.audio.play("hint")

    # ------------------------------------------------------------------ events
    def handle_event(self, e):
        if self.game.tutorial.handle_event(e, "editor"):
            return
        if self.done_timer is not None:
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_SPACE):
                self.done_timer = 0
            return

        for btn, action in ((self.btn_run, self._start_run), (self.btn_hint, self._hint),
                            (self.btn_reset, self._reset), (self.btn_back, self._back)):
            if btn.handle(e):
                action()
                return

        if e.type == pygame.MOUSEWHEEL:
            if CONSOLE_RECT.collidepoint(pygame.mouse.get_pos()):
                self.console_scroll = max(0, self.console_scroll - e.y * 3)
                return
            if GOAL_RECT.collidepoint(pygame.mouse.get_pos()):
                self.goal_scroll = max(0, self.goal_scroll - e.y * 24)
                return

        r = self.editor.handle_event(e)
        if r == "run":
            self._start_run()
            return
        if r == "typed":
            self.error_line = None
            return

        if e.type == pygame.KEYDOWN and not (e.mod & pygame.KMOD_CTRL):
            if e.key == pygame.K_ESCAPE:
                self._back()
            elif e.key == pygame.K_h and not self.editor.focus:
                self._hint()
            elif e.key == pygame.K_F5:
                self._start_run()
        if e.type == pygame.KEYDOWN and (e.mod & pygame.KMOD_CTRL):
            if e.key == pygame.K_r:
                self._reset()
            elif e.key == pygame.K_h:
                self._hint()

    def _reset(self):
        self.editor.set_text(self.level.code)
        self.error_line = None
        self.assisted = False
        self.console.append(("Code reset to the original broken state.", ORANGE))

    def _back(self):
        self.game.pop()

    # ---- goal panel layout (factored out so tests can verify no overlap) ----
    def _goal_layout(self):
        """Measure the goal panel regions.

        Returns (content_rect, lines, max_scroll, hint_rect, hint_lines).
        The hint (when shown) is pinned to the panel bottom at its exact
        wrapped height; goal+brief live in a clipped, scrollable region above
        it, so the two can never overlap regardless of text length.
        """
        text_w = GOAL_RECT.w - 28
        hint_lines: list[str] = []
        hint_rect = None
        if self.hint_text:
            # measure bold — that is how hints are rendered
            hint_lines = wrap_text("HINT: " + self.hint_text, 14, text_w, bold=True)[:6]
            hint_h = len(hint_lines) * 18 + 12
            hint_rect = pygame.Rect(GOAL_RECT.x + 4, GOAL_RECT.bottom - hint_h - 4,
                                    GOAL_RECT.w - 8, hint_h)
        content_bottom = (hint_rect.top - 4) if hint_rect else (GOAL_RECT.bottom - 8)
        content_rect = pygame.Rect(GOAL_RECT.x + 8, GOAL_RECT.y + 30,
                                   GOAL_RECT.w - 16,
                                   content_bottom - (GOAL_RECT.y + 30))
        lines: list[tuple[str, int, bool, tuple]] = []
        for ln in wrap_text(self.level.goal, 16, text_w, bold=True):
            lines.append((ln, 21, True, TEXT))
        lines.append(("", 8, False, TEXT))
        for ln in wrap_text(self.level.brief, 14, text_w):
            lines.append((ln, 18, False, TEXT_DIM))
        total_h = sum(h for _, h, _, _ in lines)
        max_scroll = max(0, total_h - content_rect.h)
        return content_rect, lines, max_scroll, hint_rect, hint_lines

    # ------------------------------------------------------------------ update
    def update(self, dt):
        self.t += dt
        self.editor.update(dt)
        self.particles.update(dt)
        if self.boss_flash > 0:
            self.boss_flash -= dt
        if self._thread is not None and not self._thread.is_alive():
            self._finish_run()
        if self.done_timer is not None:
            self.done_timer -= dt
            if self.done_timer <= 0:
                self.game.pop()

    # -------------------------------------------------------------------- draw
    def draw(self, screen):
        screen.fill(BG_DARK)
        state = self.game.save.level_state(self.level.id)
        draw_hud(screen, self.game, f"Code Lens — {self.level.title}")

        # sub-header: monster + attempts (ellipsized so it never hits the badge)
        typ = font(14, bold=True).render(
            {"bug_hunt": "BUG HUNT", "missing_rune": "MISSING RUNE", "boss": "★ BOSS FIGHT ★"}.get(self.level.type, ""),
            True, GOLD if self.level.is_boss else CYAN)
        type_x = EDITOR_RECT.right - typ.get_width()
        mon_info = MONSTERS.get(self.level.monster)
        x = 16
        if mon_info:
            spr = monster_sprite(mon_info["family"], int(self.t * 3) % 2)
            spr = pygame.transform.scale(spr, (36, 32))
            screen.blit(spr, (x, 56))
            x += 44
            text = ellipsize(f"{mon_info['name']} — {mon_info['error']}", 16,
                             type_x - x - 130, bold=True)
            label = font(16, bold=True).render(text, True, RED)
            screen.blit(label, (x, 62))
            x += label.get_width() + 24
        att = font(15).render(f"attempts: {state.get('attempts', 0)}", True, TEXT_DIM)
        if x + att.get_width() < type_x - 10:
            screen.blit(att, (x, 63))
        screen.blit(typ, (type_x, 63))

        self.editor.draw(screen, self.error_line)

        # ---- goal panel (measured layout: hint pinned, content clipped + scrollable)
        draw_panel(screen, GOAL_RECT)
        screen.blit(font(14, bold=True).render("GOAL", True, GOLD),
                    (GOAL_RECT.x + 14, GOAL_RECT.y + 8))
        content_rect, glines, max_scroll, hint_rect, hint_lines = self._goal_layout()
        self.goal_scroll = max(0, min(self.goal_scroll, max_scroll))
        screen.set_clip(content_rect)
        y = content_rect.y - self.goal_scroll
        for text, h, bold, color in glines:
            if text and y + h >= content_rect.y and y <= content_rect.bottom:
                screen.blit(font(16 if bold else 14, bold=bold).render(text, True, color),
                            (GOAL_RECT.x + 14, y))
            y += h
        screen.set_clip(None)
        if max_scroll > 0:
            frac = content_rect.h / (content_rect.h + max_scroll)
            bar_h = max(18, int(content_rect.h * frac))
            bar_y = content_rect.y + int((content_rect.h - bar_h) *
                                         (self.goal_scroll / max_scroll))
            pygame.draw.rect(screen, BORDER,
                             (GOAL_RECT.right - 9, bar_y, 4, bar_h), border_radius=2)
        if hint_rect:
            pygame.draw.rect(screen, (18, 32, 40), hint_rect, border_radius=6)
            pygame.draw.line(screen, BORDER, (hint_rect.x + 4, hint_rect.y),
                             (hint_rect.right - 4, hint_rect.y))
            hy = hint_rect.y + 6
            for ln in hint_lines:
                screen.blit(font(14, bold=True).render(ln, True, CYAN),
                            (GOAL_RECT.x + 14, hy))
                hy += 18

        # ---- console panel
        draw_panel(screen, CONSOLE_RECT, color=(14, 16, 26))
        screen.blit(font(14, bold=True).render("TRUNK TERMINAL", True, ACCENT),
                    (CONSOLE_RECT.x + 14, CONSOLE_RECT.y + 8))
        clip = pygame.Rect(CONSOLE_RECT.x + 8, CONSOLE_RECT.y + 30,
                           CONSOLE_RECT.w - 16, CONSOLE_RECT.h - 40)
        screen.set_clip(clip)
        line_h = 19
        total = len(self.console)
        vis = clip.h // line_h
        max_scroll = max(0, total - vis)
        self.console_scroll = min(self.console_scroll, max_scroll)
        start = max(0, total - vis - self.console_scroll)
        cy = clip.y
        for text, color in self.console[start:start + vis]:
            screen.blit(font(15, mono=True).render(text, True, color), (clip.x + 6, cy))
            cy += line_h
        if self.running:
            dots = "." * (int(self.t * 4) % 4)
            screen.blit(font(15, mono=True).render("running" + dots, True, CYAN),
                        (clip.x + 6, cy))
        screen.set_clip(None)

        # ---- buttons
        self.btn_run.enabled = not self.running and self.done_timer is None
        for b in (self.btn_run, self.btn_hint, self.btn_reset, self.btn_back):
            b.draw(screen)

        self.particles.draw(screen)

        # boss intro flash
        if self.boss_flash > 0 and self.level.is_boss:
            alpha = int(min(1.0, self.boss_flash / 2.2) * 190)
            ov = pygame.Surface((WIDTH, 90), pygame.SRCALPHA)
            ov.fill((60, 8, 16, alpha))
            screen.blit(ov, (0, HEIGHT // 2 - 45))
            name = MONSTERS.get(self.level.monster, {}).get("name", "BOSS")
            t = font(40, bold=True).render(f"⚔  {name.upper()}  ⚔", True, RED)
            t.set_alpha(alpha + 60)
            screen.blit(t, t.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        # success banner
        if self.done_timer is not None and self.summary:
            rect = pygame.Rect(WIDTH // 2 - 300, HEIGHT // 2 - 78, 600, 156)
            draw_panel(screen, rect, color=(18, 34, 26), border=GREEN, radius=12)
            t1 = font(34, bold=True).render("FIXED!", True, GREEN)
            screen.blit(t1, t1.get_rect(center=(rect.centerx, rect.y + 36)))
            s = self.summary
            parts = [f"+{s['xp']} XP", f"+{s['coins']} coins"]
            if s["combo"] >= 2:
                parts.append(f"combo x{1 + 0.15 * s['combo']:.2f}")
            if s["assisted"]:
                parts.append("(assisted)")
            t2 = font(20).render("   ".join(parts), True, GOLD)
            screen.blit(t2, t2.get_rect(center=(rect.centerx, rect.y + 78)))
            t3 = font(15).render("The world heals a little... (Enter)", True, TEXT_DIM)
            screen.blit(t3, t3.get_rect(center=(rect.centerx, rect.y + 116)))

        self.game.tutorial.draw(screen, "editor")
