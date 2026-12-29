"""Lightweight PHP syntax highlighter for the in-game editor.

A tiny hand-rolled tokenizer (no cross-line strings; block comments carry
state between lines). Returns per-line lists of (text, color) spans.
Rendered lines are cached by the editor, so speed here barely matters —
but it's fast anyway.
"""

from __future__ import annotations

import re

from .constants import (SYN_COMMENT, SYN_DEFAULT, SYN_FUNC, SYN_KEYWORD,
                        SYN_NUMBER, SYN_STRING, SYN_TAG, SYN_VARIABLE)

KEYWORDS = {
    "abstract", "and", "array", "as", "break", "callable", "case", "catch",
    "class", "clone", "const", "continue", "declare", "default", "do", "echo",
    "else", "elseif", "empty", "enum", "extends", "final", "finally", "fn",
    "for", "foreach", "function", "global", "if", "implements", "include",
    "include_once", "instanceof", "insteadof", "interface", "isset", "list",
    "match", "namespace", "new", "or", "print", "private", "protected",
    "public", "readonly", "require", "require_once", "return", "static",
    "switch", "throw", "trait", "try", "unset", "use", "var", "while", "xor",
    "yield", "true", "false", "null", "self", "parent", "this", "int",
    "float", "string", "bool", "void", "mixed", "never",
}

_token_re = re.compile(r"""
    (?P<comment>//.*|\#.*)
  | (?P<blockopen>/\*)
  | (?P<string>'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")
  | (?P<var>\$[A-Za-z_]\w*)
  | (?P<number>\b\d+(?:\.\d+)?\b)
  | (?P<word>[A-Za-z_]\w*)
  | (?P<tag><\?php|\?>)
  | (?P<other>.)
""", re.VERBOSE)


def highlight_line(line: str, in_block_comment: bool) -> tuple[list[tuple[str, tuple]], bool]:
    """Tokenize one line. Returns (spans, still_in_block_comment)."""
    spans: list[tuple[str, tuple]] = []
    i = 0
    n = len(line)
    while i < n:
        if in_block_comment:
            end = line.find("*/", i)
            if end == -1:
                spans.append((line[i:], SYN_COMMENT))
                return spans, True
            spans.append((line[i:end + 2], SYN_COMMENT))
            i = end + 2
            in_block_comment = False
            continue
        m = _token_re.match(line, i)
        if not m:
            spans.append((line[i], SYN_DEFAULT))
            i += 1
            continue
        text = m.group(0)
        if m.lastgroup == "comment":
            spans.append((text, SYN_COMMENT))
        elif m.lastgroup == "blockopen":
            in_block_comment = True
            spans.append((text, SYN_COMMENT))
        elif m.lastgroup == "string":
            spans.append((text, SYN_STRING))
        elif m.lastgroup == "var":
            spans.append((text, SYN_VARIABLE))
        elif m.lastgroup == "number":
            spans.append((text, SYN_NUMBER))
        elif m.lastgroup == "tag":
            spans.append((text, SYN_TAG))
        elif m.lastgroup == "word":
            low = text.lower()
            if low in KEYWORDS:
                spans.append((text, SYN_KEYWORD))
            else:
                # function-call heuristic: word followed by (
                rest = line[m.end():m.end() + 1]
                spans.append((text, SYN_FUNC if rest == "(" else SYN_DEFAULT))
        else:
            spans.append((text, SYN_DEFAULT))
        i = m.end()
    return spans, in_block_comment


def highlight_all(lines: list[str]) -> list[list[tuple[str, tuple]]]:
    """Highlight a whole document, threading block-comment state through."""
    out = []
    in_block = False
    for line in lines:
        spans, in_block = highlight_line(line, in_block)
        out.append(spans)
    return out
