"""Milestone 1: the display test's timing, picture, paddle and controls.

The console is tests/vcs.py, a cycle-exact 6507. It does not draw, so the
picture is checked by what the kernel writes and when: each value against the
text art in tools/glyphs.py, each cycle against the windows in SPEC.md 4.3.
"""
import os
import sys
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build"
sys.path[:0] = [str(HERE), str(HERE.parent / "tools")]
import glyphs
import m1_screens as ms
import vcs

R = vcs.TIA_REG
GRP0, GRP1, COL0, COL1, HMOVE, HMP0, HMP1, HMCLR, VBLANK = (
    R[n] for n in ("GRP0", "GRP1", "COLUP0", "COLUP1", "HMOVE", "HMP0", "HMP1", "HMCLR", "VBLANK"))
BYTES = [glyphs.to_bytes(g) for g in glyphs.GLYPHS]
PAGES = len(ms.SCREENS)
BUILDS = ("ntsc", "pal60", "paddle-ntsc", "paddle-pal60")

# The colour of each row of dots, from the top, for each style. Written out here
# and not read from the ROM, which would only be compared with itself.
SHADES = {
    tv: {ms.BLUE: [blue] * 10, ms.YELLOW: [gold] * 10, ms.GREEN: [green] * 10,
         ms.TILE: [0x0C] * 5 + [mark] * 5,
         ms.BANDS: [0x0A, green, 0x86, 0x76, 0x66, 0x56, 0x46, 0x36, gold, 0x0E]}
    for tv, blue, gold, green, mark in (("ntsc", 0x88, 0x1A, 0xC8, 0xAA), ("pal60", 0xD8, 0x2A, 0x58, 0x98))}


# The last cycle a write may land on, and the first, worked out from where the
# sprites are: a player's byte may change only while it is not being drawn.
# Copies start at 32, 64, 96 (P0) and 48, 80, 112 (P1), and 8 further on odd lines.
def windows(shift):
    out = []
    for n in range(6):
        start = 32 + 16 * n + shift             # where this byte is drawn
        after = 0 if n < 2 else (start - 32 + 8 + 68 + 2) // 3      # the copy before has ended
        out.append((after, (start + 68) // 3))
    return out


class Console:
    def __init__(self, tv="paddle-ntsc", seed=1, charge=None):
        self.shades = SHADES[tv.split("-")[-1]]
        self.rom = (BUILD / f"sparrow-m1-{tv}.bin").read_bytes()
        self.sym = vcs.symbols(BUILD / f"m1-{tv}.sym")
        self.run = vcs.Run(self.rom, self.sym, "random", seed)
        self.m = m = self.run.m
        self.charge, self.let_go = charge, None
        self.waits = set()                      # where in a line the frame's WSYNCs land
        read = m.read

        def with_paddle(addr):
            a = addr & 0x1FFF
            if a & 0x1080 == 0 and a & 0x0F == 8:       # INPT0
                up = charge is not None and self.let_go is not None \
                    and m.clk - self.let_go >= charge * 76
                return (0x80 if up else 0) | 0x08       # the bus leaves its last byte below
            return read(addr)
        m.read = with_paddle
        m.on_tia = self.tia

    def tia(self, line, landing, r, v, pc):
        if r == R["WSYNC"] and self.sym["Frame"] <= pc < self.sym["Load"]:
            self.waits.add(landing)
        if r == VBLANK:
            self.let_go = None if v & 0x80 else self.m.clk

    def frames(self, n, **inputs):
        return [self.run.frame(**inputs) for _ in range(n)]

    def press(self, **inputs):
        return self.frames(3, **inputs) + self.frames(3)

    def look(self):
        """One frame's TIA writes, as {line of the picture: [(landing, reg, value)]}, and its start."""
        self.m.writes, self.m.logging = [], True
        length = self.run.frame()
        self.m.logging = False
        first = self.m.vsync_lines[-2]
        lines, on = {}, None
        for line, landing, r, v, _ in self.m.writes:
            if r == VBLANK and v == 0:
                on = line
        for line, landing, r, v, _ in self.m.writes:
            lines.setdefault(line - on, []).append((landing, r, v))
        return lines, on - first, length


def expected_cells(c, page):
    """The 96 codes the screen should hold, with the parts that change."""
    cells = [list(row) for row, _ in ms.SCREENS[page]]
    if page in ms.HAS_VIEW:
        cells[7][6:] = glyphs.text(" BLEND" if c.run.ram("blend") else "STEADY")
    if page == ms.PADDLE_SCREEN:
        for row, name in ((1, "paddle"), (2, "lowS"), (3, "highS")):
            cells[row][10:] = glyphs.text("%02d" % c.run.ram(name))
        cells[5][min(11, c.run.ram("paddle") // 7)] = glyphs.CODES["^"]
    return cells


def check_picture(c, page):
    """-> a list of what is wrong with this frame"""
    wrong = []
    lines, top, length = c.look()
    if length != 262:
        wrong.append(f"{length} lines")
    want = expected_cells(c, page)
    for row in range(8):
        for dots in range(10):                  # from the top
            for odd in (0, 1):
                at = row * 24 + 4 + dots * 2 + odd
                got = lines.get(at, [])
                where = f"screen {page} row {row} dots {dots} {'odd' if odd else 'even'}"
                grp = [(l, r, v) for l, r, v in got if r in (GRP0, GRP1)]
                if [r for _, r, _ in grp] != [GRP0, GRP1] * 3:
                    wrong.append(where + ": not six writes in turn")
                    continue
                if [v for _, _, v in grp] != [BYTES[want[row][k * 2 + odd]][9 - dots] for k in range(6)]:
                    wrong.append(where + ": wrong dots")
                for (l, _, _), (first, last) in zip(grp, windows(8 * odd)):
                    if not first <= l <= last:
                        wrong.append(f"{where}: a write on {l}, not {first} to {last}")
                other = [(l, r, v) for l, r, v in got if r not in (GRP0, GRP1)]
                if odd:
                    if len(other) != 3 or other != [(3, HMOVE, other[0][2]), (29, HMCLR, other[1][2]),
                                 (73, HMOVE, other[2][2])]:
                        wrong.append(f"{where}: {other}")
                else:
                    shade = c.shades[ms.SCREENS[page][row][1]][dots]
                    if other != [(3, COL0, shade), (6, COL1, shade), (61, HMP0, 0x80), (65, HMP1, 0x80)]:
                        wrong.append(f"{where}: {other}")
    return wrong, top


# ---- jobs for the pool ----------------------------------------------------------
def pictures(job):
    tv, view, seed = job
    c = Console(tv, seed)
    lengths = set(c.frames(6)) | (set(c.press(select=True)) if view else set())
    wrong, tops = [], []
    for page in range(PAGES if "paddle" in tv else PAGES - 1):
        if c.run.ram("page") != page:
            wrong.append(f"on screen {c.run.ram('page')}, not {page}")
        for _ in range(2):
            w, top = check_picture(c, page)
            wrong += w
            tops.append(top)
        lengths |= set(c.press(stick="R"))
    m = c.m
    c.frames(60)
    return dict(wrong=wrong[:5], waits=c.waits, tops=tops, lengths=lengths, back=c.run.ram("page"),
                bad=(m.bad_reads[:3], m.bad_writes[:3], m.timer_overruns[:3]),
                spare=min(h for _, h in m.timer_headroom))


def paddle(charge):
    c = Console(charge=charge)
    lengths = set(c.frames(5))
    return charge, c.run.ram("paddle"), lengths


def controls(_):
    c = Console()
    c.frames(5)
    seen = [c.run.ram("page")]
    for stick in "LLRRR":
        c.press(stick=stick)
        seen.append(c.run.ram("page"))
    c.frames(30, stick="R")                     # held down: once only
    seen.append(c.run.ram("page"))
    views = []
    for how in ("select", "fire"):
        c.press(**{how: True})
        views.append(c.run.ram("blend"))
    c.press(reset=True)
    return seen, views, c.run.ram("page")


CHARGES = [0, 1, 4, 5, 23, 24, 50, 96, 97, 100, 140, 170, 190, 191, 250, None]


class DisplayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 1)) as pool:
            jobs = [(tv, view, n) for n, tv in enumerate(BUILDS) for view in (0, 1)]
            shots = pool.map(pictures, jobs)
            turns = pool.map(paddle, CHARGES)
            moves = pool.submit(controls, None)
            cls.all = list(shots)
            cls.steady, cls.blend = cls.all[0::2], cls.all[1::2]
            cls.turns, cls.moves = list(turns), moves.result()

    def test_every_dot_and_every_cycle(self):
        for r in self.all:
            self.assertEqual(r["wrong"], [])

    def test_262_lines_on_every_screen(self):
        for r in self.all:
            self.assertEqual(r["lengths"], {262})
            self.assertEqual(r["back"], 0)              # past the last screen is the first
            self.assertEqual(r["bad"], ([], [], []))
            self.assertGreater(r["spare"], 100)
            self.assertLessEqual(max(r["waits"]), 70, "a wait ends too near the end of a line")

    def test_steady_stays_and_blend_moves_one_line(self):
        for r in self.steady:
            self.assertEqual(len(set(r["tops"])), 1)
        for r in self.blend:
            a, b = r["tops"][0::2], r["tops"][1::2]
            self.assertTrue(all(abs(x - y) == 1 for x, y in zip(a, b)))
            self.assertEqual(max(r["tops"]) - min(r["tops"]), 1)

    def test_paddle_counts_pairs_of_lines(self):
        for charge, got, lengths in self.turns:
            with self.subTest(charge):
                # pairs of lines whose reading comes before the input goes high
                reads = [row * 24 + 4 + 2 * d for row in range(8) for d in range(10)]
                want = 80 if charge is None else sum(at * 76 + 68 < charge * 76 for at in reads)
                self.assertLessEqual(abs(got - want), 1)
                self.assertEqual(lengths, {262})
        values = [got for _, got, _ in self.turns]
        self.assertEqual(values, sorted(values))
        self.assertEqual((values[0], values[-1]), (0, 80))

    def test_controls(self):
        seen, views, after_reset = self.moves
        last = PAGES - 1
        self.assertEqual(seen, [0, last, last - 1, last, 0, 1, 2])
        self.assertEqual((views, after_reset), ([1, 0], 0))

    def test_glyphs_fit(self):
        self.assertEqual(len(set(map(tuple, BYTES))), len(BYTES))
        self.assertTrue(all(not b & 1 for g in BYTES for b in g))
        for tv in BUILDS:
            rom = (BUILD / f"sparrow-m1-{tv}.bin").read_bytes()
            sym = vcs.symbols(BUILD / f"m1-{tv}.sym")
            for n, g in enumerate(BYTES):
                at = rom[sym["GlyphLo"] - 0xF000 + n] | rom[sym["GlyphHi"] - 0xF000 + n] << 8
                self.assertLessEqual((at & 0xFF) + 9, 0xFF, "a glyph crosses a page")
                self.assertEqual(list(rom[at - 0xF000:at - 0xF000 + 10]), g)
            self.assertIn(b"\xAD\xE5\xFF", rom)
            self.assertEqual(rom[0x3FE0:0x3FEC], b"\xFF" * 12)


if __name__ == "__main__":
    unittest.main()
