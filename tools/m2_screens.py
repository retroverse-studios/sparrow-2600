#!/usr/bin/env python3
"""The screens, names and colours of milestone 2's tile test.

    python3 tools/m2_screens.py gen       write gen/m2_screens.asm and gen/m2_styles.asm
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glyphs import CODES, MARKERS, text
from m1_screens import BLUE, GREEN, TILE, YELLOW, row, solitaire, words

SP = CODES[" "]
NAMES = ([f"{n} {suit}" for suit in ("DOTS", "BAMBOO", "CHARACTERS") for n in range(1, 10)]
         + ["EAST WIND", "SOUTH WIND", "WEST WIND", "NORTH WIND"]
         + ["RED DRAGON", "GREEN DRAGON", "WHITE DRAGON"]
         + [f"FLOWER {n}" for n in range(1, 5)] + [f"SEASON {n}" for n in range(1, 5)])

# Colour sets: ordinary text, headings, hints, a tile's digit, the mark under it.
# The first is milestone 1's and the last is high contrast. The PAL ones are the nearest that 6502.ts's
# palettes give, or a little brighter.
SETS = {
    "ntsc": [(0x88, 0x1A, 0xC8, 0x0C, 0xAA), (0x9C, 0x1E, 0xCC, 0x0E, 0x1C),
             (0xAC, 0x1E, 0xCC, 0x1E, 0xCA), (0x0C, 0x3C, 0xCC, 0x0E, 0x4C),
             (0x0E, 0x0E, 0x0E, 0x0E, 0x0E)],
    "pal60": [(0xD8, 0x2A, 0x58, 0x0C, 0x98), (0xBC, 0x2E, 0x5A, 0x0E, 0x2C),
              (0x9C, 0x2E, 0x5A, 0x2E, 0x58), (0x0C, 0x4A, 0x5A, 0x0E, 0x6A),
              (0x0E, 0x0E, 0x0E, 0x0E, 0x0E)],
}


def shades(tv, which):
    """{style: the colour of each of the ten rows of dots, from the top}"""
    words_, heading, hint, digit, mark = SETS[tv][which]
    return {BLUE: [words_] * 10, YELLOW: [heading] * 10, GREEN: [hint] * 10,
            TILE: [digit] * 5 + [mark] * 5}


def label(s, tiles):
    return row(text(s.ljust(12 - len(tiles))) + tiles)


KEY = [(words("FIRE STARTS"), YELLOW),
       (label("DOTS", [4]), TILE), (label("BAMBOO", [13]), TILE), (label("CHARACTERS", [22]), TILE),
       (label("FLOWER", [35]), TILE), (label("SEASON", [39]), TILE),
       (label("WINDS", [27, 28, 29, 30]), TILE), (label("DRAGONS", [31, 32, 33]), TILE)]
QUIZ = [(words("   OF 42"), BLUE), (words(""), BLUE), (words(""), BLUE), (words(""), TILE),
        (words(""), BLUE), (words(""), YELLOW), (words(""), BLUE), (words(""), GREEN)]
END = [(words("   OF 42"), YELLOW), (words("MISSED"), BLUE)] + [(words(""), TILE)] * 4 + [
       (words("38 IS A PASS"), BLUE), (words("FIRE  AGAIN"), GREEN)]
BOARD = [(words("        SET"), BLUE)] + solitaire()[1:7] + [(words("USE JOYSTICK"), GREEN)]
SCREENS = [KEY, QUIZ, END, BOARD]
P_KEY, P_QUIZ, P_END, P_BOARD = range(4)

ASK = ["", "SAY ITS NAME", "FIRE  ANSWER"]          # rows 5 to 7, before and after fire
TOLD = ["", "GOT IT ?", "< NO   YES >"]             # the name goes in the first


def data(cells):
    return "        .byte " + ",".join(map(str, cells))


def screens():
    out = ["; Made by tools/m2_screens.py. Do not edit."]
    out.append("SETS    = %d" % len(SETS["ntsc"]))
    out += ["%s = %d" % (n, p) for n, p in (("P_KEY", 0), ("P_QUIZ", 1), ("P_END", 2), ("P_BOARD", 3))]
    for n, s in enumerate(SCREENS):
        assert len(s) == 8
        out += ["Screen%d" % n] + [data(cells) for cells, _ in s] + [data(style for _, style in s)]
    for name, lines in (("Ask", ASK), ("Told", TOLD)):
        out += [name] + [data(words(s)) for s in lines]
    assert len(NAMES) == 42
    out += ["Names"] + [data(words(s)) for s in NAMES]
    out += ["Markers"] + [data(text(name.ljust(7)) + [SP]) for name in MARKERS]
    for half, sign in (("Lo", "<"), ("Hi", ">")):
        out.append("Screen%s .byte " % half + ",".join(f"{sign}Screen{n}" for n in range(4)))
        out.append("Name%s .byte " % half + ",".join(f"{sign}(Names+{12 * n})" for n in range(42)))
    return "\n".join(out) + "\n"


def styles():
    """Bottom row first, with a byte before it that is not used, as the kernel wants."""
    out = ["; Made by tools/m2_screens.py. Do not edit. Follows the label Styles."]
    for n, tv in enumerate(("pal60", "ntsc")):
        out.append("    IF PAL" if n == 0 else "    ELSE")
        for which in range(len(SETS[tv])):
            s = shades(tv, which)
            out += [data([0] + s[style][::-1]) for style in range(4)]
    out += ["    ENDIF", "        .byte " + ",".join("<(Styles+%d)" % (11 * n) for n in range(4 * len(SETS["ntsc"])))]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    Path(sys.argv[1], "m2_screens.asm").write_text(screens())
    Path(sys.argv[1], "m2_styles.asm").write_text(styles())
