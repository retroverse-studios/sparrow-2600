#!/usr/bin/env python3
"""The screens of milestone 1's display test: 96 screen codes and 8 row styles each.

    python3 tools/m1_screens.py gen       write gen/m1_screens.asm
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sparrow_reference as ref
from glyphs import CODES, RAISED, text

BLUE, YELLOW, GREEN, TILE, BANDS = range(5)     # styles, as in src/m1_display.asm
SP = CODES[" "]


def row(cells):
    cells = list(cells)
    assert len(cells) <= 12, cells
    return cells + [SP] * (12 - len(cells))


def words(s):
    return row(text(s))


def tile_page(title, lift):
    t = [n + lift for n in range(42)]
    gap = [SP]
    return [(words(title), YELLOW),
            (row(gap + t[0:9]), TILE), (row(gap + t[9:18]), TILE), (row(gap + t[18:27]), TILE),
            (row(gap + t[27:31] + gap + t[31:34]), TILE),
            (row(gap + t[34:38] + gap + t[38:42]), TILE),
            (words(""), BLUE), (words("VIEW"), GREEN)]


def solitaire():
    """A full board as dealt: the top tile in each place, raised if one is under it."""
    random.seed(2600)
    deal, _ = ref.make_deal("FULL", "NORMAL")
    top = {}
    for (z, x, y), tile in sorted(deal.items()):
        top[x, y] = tile + (RAISED if z else 0)
    board = [(row(top[x, y] for x in range(12)), TILE) for y in range(6)]
    return [(words("144 MOVES 13"), BLUE)] + board + [(words("5 BAMBOO"), GREEN)]


def table():
    W, N, E, S, R, WHITE = 29, 30, 27, 28, 31, 33
    d, b, c = (lambda n: n - 1), (lambda n: n + 8), (lambda n: n + 17)
    river = [W, b(9), d(9), c(9), S, d(3), b(4), N, c(3), WHITE, c(4), d(1)]
    hand = [d(2), d(3), b(4), b(5), b(6), c(8), c(8)]
    return [(words("E1 SOUTH  63"), BLUE), (words("C1 DISCARDS"), BLUE),
            (row(river), TILE), (row([b(5), b(6), b(7)]), TILE),
            (words("CHOW   NO"), YELLOW),
            (row([SP, SP] + hand + [SP, SP] + text("T")), TILE),
            (row([SP, SP, E, R, R] + [SP] * 6 + text("?")), TILE), (words("1 DOTS"), GREEN)]


SCREENS = [
    tile_page("SPARROW 2600", 0),
    tile_page("RAISED TILES", RAISED),
    [(words("ABCDEFGHIJKL"), BLUE), (words("MNOPQRSTUVWX"), BLUE), (words("YZ0123456789"), BLUE),
     (words(". - ? ^"), BLUE), (words("NINE DOTS"), YELLOW), (words("RED DRAGON"), BLUE),
     (words("5 CHARACTERS"[:12]), GREEN), (words("VIEW"), GREEN)],
    [(words("SPARROW 2600"), YELLOW), (words("GAME   TABLE"), BLUE), (words("RULES HONG K"), BLUE),
     (words("PEOPLE     1"), BLUE), (words("INPUT SHARED"), BLUE), (words("LEVEL NORMAL"), BLUE),
     (words("MORE"), BLUE), (words("START"), GREEN)],
    solitaire(),
    table(),
    [(row([CODES["#"]] * 12), BANDS), (row([CODES["#"], SP] * 6), BANDS),
     (row([SP, CODES["#"]] * 6), BANDS), (row([CODES["#"]] * 12), TILE),
     (row([CODES["#"], SP, SP, SP] * 3), TILE), (row([SP, SP, CODES["#"], SP] * 3), TILE),
     (row([CODES["#"]] * 12), BANDS), (words("VIEW"), GREEN)],
    [(words("PADDLE"), YELLOW), (words("NOW"), BLUE), (words("LOWEST"), BLUE), (words("HIGHEST"), BLUE),
     (row(range(12)), TILE), (words(""), GREEN), (words("LEFT PORT"), BLUE), (words("VIEW"), GREEN)],
]
PADDLE_SCREEN = len(SCREENS) - 1        # only the paddle build shows it
HAS_VIEW = [n for n, s in enumerate(SCREENS) if s[7][0][:4] == text("VIEW")]


def asm():
    out = ["; Made by tools/m1_screens.py. Do not edit.", "SCREENS = %d" % len(SCREENS),
           "S_PADDLE = %d" % PADDLE_SCREEN]
    for n, s in enumerate(SCREENS):
        assert len(s) == 8
        out.append("Screen%d" % n)
        out += ["        .byte " + ",".join(map(str, cells)) for cells, _ in s]
        out.append("        .byte " + ",".join(str(style) for _, style in s))
    out.append("ScreenLo .byte " + ",".join("<Screen%d" % n for n in range(len(SCREENS))))
    out.append("ScreenHi .byte " + ",".join(">Screen%d" % n for n in range(len(SCREENS))))
    out.append("ShowView .byte " + ",".join(str(int(n in HAS_VIEW)) for n in range(len(SCREENS))))
    out.append("Steady  .byte " + ",".join(map(str, text("STEADY"))))
    out.append("Blend   .byte " + ",".join(map(str, text(" BLEND"))))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    Path(sys.argv[1], "m1_screens.asm").write_text(asm())
