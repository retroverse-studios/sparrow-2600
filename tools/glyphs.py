#!/usr/bin/env python3
"""The tiles and letters of Sparrow 2600, drawn as text, 7 dots by 10.

    python3 tools/glyphs.py gen       write gen/glyphs.asm, and a set for each raised marker
    python3 tools/glyphs.py show      print every glyph

A screen code is a glyph's number: 0-41 are the tiles, as in SPEC.md section
4.5, 42-83 the same tiles raised, and the rest are text.

Milestone 2 compares four ways to mark a raised tile, so there is a set of
glyphs for each: gen/glyphs_line.asm, and the same as plain data in .bin files,
for banks that must have the same layout as that one. They have two more signs than
gen/glyphs.asm, which stays as it was for milestone 1.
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
    "dots": "....... #..#..# #..#..# ....... .......",
    "bamboo": "....... .##.##. .##.##. ....... .......",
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


# Only in the sets for milestone 2, after everything else
EXTRA = {
    "<": "..... ...#. ..##. .###. ..##. ...#. .....",
    ">": "..... .#... .##.. .###. .##.. .#... .....",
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


def line(t):
    return t[:9] + ["#######"]


def corners(t):
    return t[:9] + ["##...##"]


def shadow(t):
    """A side and a base, one dot into the gap before the next tile."""
    return [t[0] + "."] + [r + "#" for r in t[1:9]] + [".#######"]


def solid(t):
    """A lit block with the figure cut out."""
    return [r.translate({35: ".", 46: "#"}) for r in t]


MARKERS = {"LINE": line, "CORNERS": corners, "SHADOW": shadow, "SOLID": solid}


def marker_set(name):
    """The glyphs with the raised tiles drawn another way, and the extra signs."""
    flat = GLYPHS[:RAISED]
    return (flat + [MARKERS[name](t) for t in flat] + GLYPHS[2 * RAISED:]
            + [middle(rows) + ["......."] * 3 for rows in EXTRA.values()])


CODES.update({c: len(GLYPHS) + n for n, c in enumerate(EXTRA)})


def to_bytes(glyph):
    """Ten bytes, bottom row first, because the kernel counts down."""
    return [int(r.replace("#", "1").replace(".", "0").ljust(8, "0"), 2) for r in reversed(glyph)]


def text(s):
    return [CODES[c] for c in s]


def asm(glyphs):
    out = ["; Made by tools/glyphs.py. Do not edit.", "GlyphData"]
    for n, g in enumerate(glyphs):
        if n % PER_PAGE == 0 and n:
            out.append("        ds 256-%d, 0" % (PER_PAGE * HIGH))
        out.append("        .byte " + ",".join("$%02X" % b for b in to_bytes(g)) + " ; %d" % n)
    out.append("GlyphEnd")
    lo = ["<(GlyphData+%d)" % (n // PER_PAGE * 256 + n % PER_PAGE * HIGH) for n in range(len(glyphs))]
    for name, half in (("GlyphLo", lo), ("GlyphHi", [x.replace("<", ">") for x in lo])):
        out.append(name)
        out += ["        .byte " + ",".join(half[i:i + 6]) for i in range(0, len(half), 6)]
    out += ["GLYPHS  = %d" % len(glyphs), "CH_0    = %d" % CODES["0"], "CH_SP   = %d" % CODES[" "],
            "CH_UP   = %d" % CODES["^"]]
    return "\n".join(out) + "\n"


def raw(glyphs):
    """The bytes that asm() assembles to, at $F000."""
    at = [0xF000 + n // PER_PAGE * 256 + n % PER_PAGE * HIGH for n in range(len(glyphs))]
    out = bytearray(at[-1] - 0xF000 + HIGH)
    for a, g in zip(at, glyphs):
        out[a - 0xF000:a - 0xF000 + HIGH] = bytes(to_bytes(g))
    return bytes(out) + bytes(a & 0xFF for a in at) + bytes(a >> 8 for a in at)


if __name__ == "__main__":
    if sys.argv[1:] == ["show"]:
        for i in range(0, len(GLYPHS), 12):
            for r in range(HIGH):
                print("  ".join(g[r] for g in GLYPHS[i:i + 12]))
            print()
    elif len(sys.argv) == 2:
        Path(sys.argv[1], "glyphs.asm").write_text(asm(GLYPHS))
        for name in MARKERS:
            Path(sys.argv[1], f"glyphs_{name.lower()}.bin").write_bytes(raw(marker_set(name)))
        Path(sys.argv[1], "glyphs_line.asm").write_text(asm(marker_set("LINE")))
    else:
        sys.exit(__doc__)
