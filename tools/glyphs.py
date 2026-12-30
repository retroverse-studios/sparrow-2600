#!/usr/bin/env python3
"""The tiles and letters of Sparrow 2600, drawn as text, 7 dots by 10.

    python3 tools/glyphs.py gen       write gen/glyphs.asm
    python3 tools/glyphs.py show      print every glyph

A screen code is a glyph's number: 0-41 are the tiles, as in SPEC.md section
4.5, 42-83 the same tiles raised, and the rest are text.
"""
import sys
from pathlib import Path

WIDE, HIGH, PER_PAGE = 7, 10, 25

DIGITS = {
    1: "..#.. .##.. ..#.. ..#.. .###.",
    2: "####. ....# .###. #.... #####",
    3: "####. ....# .###. ....# ####.",
    4: "#..#. #..#. ##### ...#. ...#.",
    5: "##### #.... ####. ....# ####.",
    6: ".###. #.... ####. #...# .###.",
    7: "##### ....# ...#. ..#.. ..#..",
    8: ".###. #...# .###. #...# .###.",
    9: ".###. #...# .#### ....# .###.",
}
# rows 5 to 9, under the digit
MARKS = {
    "dots": "....... .##.##. .##.##. ....... .......",
    "bamboo": "....... #..#..# #..#..# ....... .......",
    "characters": "....... ####### ....... ....... .......",
    "flower": "....... #.#.#.# .#.#.#. ....... .......",
    "season": "....... ..###.. .#####. ....... .......",
}
TALL = {
    "E": "##### #.... #.... ####. ####. #.... #.... ##### .....",
    "S": ".#### #.... #.... .###. .###. ....# ....# ####. .....",
    "W": "#...# #...# #...# #...# #.#.# #.#.# ##.## #...# .....",
    "N": "#...# ##..# ##..# #.#.# #.#.# #..## #..## #...# .....",
    "R": "####. #...# #...# ####. ####. #.#.. #..#. #...# .....",
    "G": ".###. #...# #.... #.... #.### #...# #...# .###. .....",
    "white": "##### #...# #...# #...# #...# #...# #...# #...# #####",
}
FONT = {
    "0": ".###. #...# #..## #.#.# ##..# #...# .###.",
    "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ..##. .#... #.... #####",
    "3": ".###. #...# ....# ..##. ....# #...# .###.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.",
    "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": ".###. #.... #.... ####. #...# #...# .###.",
    "7": "##### ....# ...#. ...#. ..#.. ..#.. ..#..",
    "8": ".###. #...# #...# .###. #...# #...# .###.",
    "9": ".###. #...# #...# .#### ....# ....# .###.",
    "A": ".###. #...# #...# ##### #...# #...# #...#",
    "B": "####. #...# #...# ####. #...# #...# ####.",
    "C": ".###. #...# #.... #.... #.... #...# .###.",
    "D": "####. #...# #...# #...# #...# #...# ####.",
    "E": "##### #.... #.... ####. #.... #.... #####",
    "F": "##### #.... #.... ####. #.... #.... #....",
    "G": ".###. #...# #.... #.### #...# #...# .###.",
    "H": "#...# #...# #...# ##### #...# #...# #...#",
    "I": ".###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.",
    "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "K": "#...# #..#. #.#.. ##... #.#.. #..#. #...#",
    "L": "#.... #.... #.... #.... #.... #.... #####",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    "N": "#...# ##..# ##..# #.#.# #..## #..## #...#",
    "O": ".###. #...# #...# #...# #...# #...# .###.",
    "P": "####. #...# #...# ####. #.... #.... #....",
    "Q": ".###. #...# #...# #...# #.#.# #..#. .##.#",
    "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "S": ".#### #.... #.... .###. ....# ....# ####.",
    "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.",
    "V": "#...# #...# #...# #...# #...# .#.#. ..#..",
    "W": "#...# #...# #...# #.#.# #.#.# ##.## #...#",
    "X": "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..",
    "Z": "##### ....# ...#. ..#.. .#... #.... #####",
    " ": "..... ..... ..... ..... ..... ..... .....",
    ".": "..... ..... ..... ..... ..... .##.. .##..",
    "-": "..... ..... ..... ##### ..... ..... .....",
    "?": ".###. #...# ....# ..##. ..#.. ..... ..#..",
    "^": "..#.. .###. ##### ..#.. ..#.. ..#.. ..#..",
}


def middle(rows):
    return ["." + r + "." for r in rows.split()]


def build():
    """-> (list of glyphs, each ten strings; text -> screen code)"""
    tiles = []
    for suit in ("dots", "bamboo", "characters"):
        tiles += [middle(DIGITS[n]) + MARKS[suit].split() for n in range(1, 10)]
    tiles += [middle(TALL[n]) + ["......."] for n in ("E", "S", "W", "N", "R", "G", "white")]
    for kind in ("flower", "season"):
        tiles += [middle(DIGITS[n]) + MARKS[kind].split() for n in range(1, 5)]
    glyphs = tiles + [t[:9] + ["#######"] for t in tiles]
    codes = {}
    for ch, rows in FONT.items():
        codes[ch] = len(glyphs)
        glyphs.append(middle(rows) + ["......."] * 3)
    codes["#"] = len(glyphs)                    # every dot, for lining things up
    glyphs.append(["#######"] * HIGH)
    for g in glyphs:
        assert len(g) == HIGH and all(len(r) == WIDE and set(r) <= {"#", "."} for r in g), g
    return glyphs, codes


GLYPHS, CODES = build()
RAISED = 42


def to_bytes(glyph):
    """Ten bytes, bottom row first, because the kernel counts down."""
    return [int(r.replace("#", "1").replace(".", "0") + "0", 2) for r in reversed(glyph)]


def text(s):
    return [CODES[c] for c in s]


def asm():
    out = ["; Made by tools/glyphs.py. Do not edit.", "GlyphData"]
    for n, g in enumerate(GLYPHS):
        if n % PER_PAGE == 0 and n:
            out.append("        ds 256-%d, 0" % (PER_PAGE * HIGH))
        out.append("        .byte " + ",".join("$%02X" % b for b in to_bytes(g)) + " ; %d" % n)
    out.append("GlyphEnd")
    lo = ["<(GlyphData+%d)" % (n // PER_PAGE * 256 + n % PER_PAGE * HIGH) for n in range(len(GLYPHS))]
    for name, half in (("GlyphLo", lo), ("GlyphHi", [x.replace("<", ">") for x in lo])):
        out.append(name)
        out += ["        .byte " + ",".join(half[i:i + 6]) for i in range(0, len(half), 6)]
    out += ["GLYPHS  = %d" % len(GLYPHS), "CH_0    = %d" % CODES["0"], "CH_SP   = %d" % CODES[" "],
            "CH_UP   = %d" % CODES["^"]]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["show"]:
        for i in range(0, len(GLYPHS), 12):
            for r in range(HIGH):
                print("  ".join(g[r] for g in GLYPHS[i:i + 12]))
            print()
    elif len(sys.argv) == 2:
        Path(sys.argv[1], "glyphs.asm").write_text(asm())
    else:
        sys.exit(__doc__)
